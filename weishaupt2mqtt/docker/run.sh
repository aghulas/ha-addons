#!/usr/bin/env bash
set -euo pipefail

OPTIONS_FILE="/data/options.json"
OPT_ARGS=()

if [ -f "${OPTIONS_FILE}" ]; then
    OPT_ARGS=(--options "${OPTIONS_FILE}")
    EBUSD_EXTERNAL="${EBUSD_EXTERNAL:-$(jq -r '.ebusd_external // false' "${OPTIONS_FILE}")}"
    EBUS_DEVICE="${EBUS_DEVICE:-$(jq -r '.ebus_device // ""' "${OPTIONS_FILE}")}"
    EBUSD_ADDRESS="${EBUSD_ADDRESS:-$(jq -r '.ebusd_address // "31"' "${OPTIONS_FILE}")}"
    LOG_LEVEL="${LOG_LEVEL:-$(jq -r '.log_level // "INFO"' "${OPTIONS_FILE}")}"
    REPORT_RAW_READS="${REPORT_RAW_READS:-$(jq -r '.report_raw_reads // false' "${OPTIONS_FILE}")}"
    SCAN_ADDRESSES="${SCAN_ADDRESSES-$(jq -r 'if has("scan_addresses") then (.scan_addresses // "") else "08" end' "${OPTIONS_FILE}")}"
    export WEISHAUPT_STATE_FILE="${WEISHAUPT_STATE_FILE:-/data/state.json}"
else
    EBUSD_EXTERNAL="${EBUSD_EXTERNAL:-false}"
    EBUS_DEVICE="${EBUS_DEVICE:-}"
    EBUSD_ADDRESS="${EBUSD_ADDRESS:-31}"
    LOG_LEVEL="${LOG_LEVEL:-INFO}"
    REPORT_RAW_READS="${REPORT_RAW_READS:-false}"
    SCAN_ADDRESSES="${SCAN_ADDRESSES-08}"
fi

EBUSD_PID=""
cleanup() {
    if [ -n "${EBUSD_PID}" ] && kill -0 "${EBUSD_PID}" 2>/dev/null; then
        kill "${EBUSD_PID}" 2>/dev/null || true
        wait "${EBUSD_PID}" 2>/dev/null || true
    fi
}
trap cleanup EXIT INT TERM

# One command on the internal ebusd's command port; prints its answer (up to the empty line that ends it).
ebusd_command() {
    local line answer=""
    { exec 3<>/dev/tcp/127.0.0.1/8888; } 2>/dev/null || return 1
    printf '%s\n' "$1" >&3
    while IFS= read -r -t 30 line <&3; do
        [ -z "${line}" ] && break
        answer+="${line}"$'\n'
    done
    exec 3<&- 3>&-
    printf '%s' "${answer}"
}

# Started with plain --scanconfig, ebusd asks the bus which participants exist (the broadcast inquiry) and then
# scans every slave it has seen, or whose master it has seen, for some minutes after the start. A boiler that
# nothing addresses (a lone WTC-OB at 08, whose automat only broadcasts its status from f1) is never seen, so no
# file is loaded for it. --scanconfig=08 would scan 08 but replace the broadcast inquiry, and lose the devices
# found only by it (room units, heating modules). So ebusd keeps the inquiry, and each address of scan_addresses
# that has no file yet is scanned once by hand: the answer makes the address seen, and ebusd's own scan, still
# running then, loads its file. A scan is a read of the identification; nothing is written.
scan_missing_addresses() {
    local address info line answer try
    for address in ${SCAN_ADDRESSES//,/ }; do
        address="$(printf '%s' "${address}" | tr 'A-F' 'a-f')"
        if ! [[ "${address}" =~ ^[0-9a-f]{2}$ ]]; then
            echo "WARNING: scan_addresses: '${address}' is not a two-digit hex address, skipped" >&2
            continue
        fi
        for try in 1 2 3 4 5 6; do
            info="$(ebusd_command info || true)"
            line="$(printf '%s\n' "${info}" | grep "^address ${address}:" || true)"
            if [[ "${line}" == *'loaded "'* ]]; then
                echo "Address ${address}: definitions loaded, no scan needed."
                break
            fi
            answer="$(ebusd_command "scan ${address}" || true)"
            answer="${answer%%$'\n'*}"
            if [[ -n "${answer}" && "${answer}" != ERR* ]]; then
                echo "Address ${address}: no definitions loaded yet, scanned: ${answer}"
                break
            fi
            # Only a missing bus signal is worth waiting for; any other error means nothing answers there.
            if [[ -n "${answer}" && "${answer}" != *"no signal"* ]] || [ "${try}" = 6 ]; then
                echo "Address ${address}: no answer to the scan (${answer:-ebusd did not reply}), nothing loaded there."
                break
            fi
            sleep 10
        done
    done
}

if [ -n "${SUPERVISOR_TOKEN:-}" ]; then
    echo "Supervisor token detected, checking for MQTT service..."
    MQTT_SERVICE_JSON=$(curl -sSL -H "Authorization: Bearer ${SUPERVISOR_TOKEN}" http://supervisor/services/mqtt 2>/dev/null || true)
    if [ "$(echo "${MQTT_SERVICE_JSON}" | jq -r '.result // empty' 2>/dev/null)" = "ok" ]; then
        echo "Supervisor MQTT service available."
    fi
fi

if [ "${EBUSD_EXTERNAL}" != "true" ]; then
    if [ -z "${EBUS_DEVICE}" ]; then
        echo "ERROR: EBUS_DEVICE is required unless EBUSD_EXTERNAL=true" >&2
        exit 1
    fi
    # The installation report's reads without a definition go out as `hex`, which ebusd answers only with
    # --enablehex. Off by default: the port is bound to loopback, and the bridge sends only the reads of its fixed
    # list (report_core.py), but any other local client could then send raw telegrams too.
    EBUSD_EXTRA=()
    if [ "${REPORT_RAW_READS}" = "true" ]; then
        EBUSD_EXTRA+=(--enablehex)
    fi
    # Start internal ebusd bound to loopback only, with native ebusd MQTT disabled.
    /usr/bin/ebusd \
        --foreground \
        --device="${EBUS_DEVICE}" \
        --address="${EBUSD_ADDRESS}" \
        --scanconfig \
        --configpath=/etc/weishaupt/config \
        --localhost \
        --port=8888 \
        --loglevel=notice \
        ${EBUSD_EXTRA[@]+"${EBUSD_EXTRA[@]}"} &
    EBUSD_PID=$!

    echo "Waiting for internal ebusd on 127.0.0.1:8888..."
    for _ in $(seq 1 30); do
        if nc -z 127.0.0.1 8888 2>/dev/null; then
            break
        fi
        if ! kill -0 "${EBUSD_PID}" 2>/dev/null; then
            echo "ERROR: internal ebusd exited unexpectedly" >&2
            exit 1
        fi
        sleep 1
    done
    # Give ebusd time to complete initial broadcast scan of all slave devices
    sleep 25
    if [ -n "${SCAN_ADDRESSES// /}" ]; then
        scan_missing_addresses
    fi
fi

exec python3 -m weishaupt2mqtt --log-level "${LOG_LEVEL}" "${OPT_ARGS[@]}"
