#!/bin/bash
set -eu

cd -P -- "$(dirname "$0")"
server_dir=$PWD
jar='forge-1.12.2-14.23.5.2854.jar'
read -r checksum length < <(printf '%s' "$server_dir" | /usr/bin/cksum)
session="forge-${checksum}-${length}"

fail() {
    printf '%s\n' "$*" >&2
    exit 1
}

# Match this exact session, not a different server with a similar name.
find_session() {
    local socket state
    while read -r socket state; do
        case "$socket:$state" in
            [0-9]*."$session":'(Detached)'|[0-9]*."$session":'(Attached)')
                printf '%s\n' "$socket"
                return 0
                ;;
        esac
    done < <(LC_ALL=C screen -ls "$session" 2>/dev/null || true)
    return 1
}

command -v screen >/dev/null 2>&1 || fail 'GNU screen was not found.'
case "${1:-}" in
    start)
        command -v lockf >/dev/null 2>&1 || fail 'macOS lockf was not found.'
        [[ -f "$jar" ]] || fail "Server JAR not found: $jar"

        if [[ -x ../JAVA8/Mac/Contents/Home/bin/java ]]; then
            java='../JAVA8/Mac/Contents/Home/bin/java'
        elif [[ -x ../JAVA8/Mac/bin/java ]]; then
            java='../JAVA8/Mac/bin/java'
        elif java_home=$(/usr/libexec/java_home -F -v 1.8 2>/dev/null); then
            java="$java_home/bin/java"
        else
            fail 'Java 8 not found. Install a macOS JDK 8 or put it under ../JAVA8/Mac.'
        fi

        if ! version=$("$java" -version 2>&1); then
            fail "Could not run Java: $java ($version)"
        fi
        [[ "$version" == *'version "1.8.'* ]] || fail "Java 8 is required: $java"

        # Serialize the session lookup and start so two simultaneous launches cannot start two JVMs.
        if lockf -s -k -t 0 .forge-mac-start.lock /bin/bash ./server-control_mac.sh start-locked "$java"; then
            :
        else
            result=$?
            if [[ "$result" -eq 75 ]]; then fail 'Another start is already in progress.'; fi
            exit "$result"
        fi

        socket=$(find_session) || fail 'Forge exited during startup. Check logs/latest.log and eula.txt.'
        printf 'Forge is starting. Detach from the console with Ctrl+A, then D.\n'
        if [[ -t 0 && -t 1 && -z "${STY:-}" ]]; then
            exec screen -r "$socket"
        fi
        printf 'Open its console with: screen -r %s\n' "$socket"
        ;;
    start-locked)
        if socket=$(find_session); then
            fail "Forge is already running. Attach with: screen -r $socket"
        fi
        screen -c /dev/null -dmS "$session" "$2" \
            -Xms4G -Xmx8G -Dterminal.jline=false -Dterminal.ansi=false -jar "$jar" nogui
        # The detached process can take a moment to publish its socket.
        for ((attempt=0; attempt<20; attempt++)); do
            if find_session >/dev/null; then exit 0; fi
            sleep 0.1
        done
        fail 'Forge did not stay running. Check logs/latest.log and eula.txt.'
        ;;
    stop)
        socket=$(find_session) || fail 'No server started with start_mac.sh is running in this folder.'
        # Clear any unfinished console input and submit the normal Minecraft stop command.
        screen -S "$socket" -p 0 -X stuff $'\025stop\r' ||
            fail 'Could not deliver stop. Check the server console.'
        printf 'Stop sent. Waiting for Forge to save and exit...\n'
        for ((attempt=0; attempt<60; attempt++)); do
            current=$(find_session) || current=''
            if [[ "$current" != "$socket" ]]; then
                printf 'Forge session ended.\n'
                exit 0
            fi
            sleep 1
        done
        fail 'Forge has not exited yet. The stop command was sent; check the console.'
        ;;
    *)
        fail 'Use start_mac.sh or stop_mac.sh.'
        ;;
esac
