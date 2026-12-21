# espera ate N partidas votadas ou o motor parar (max 9 min)
cd "$(dirname "$0")"; for i in $(seq 54); do n=$(/data/data/com.termux/files/usr/bin/grep -c PLACAR logs/seed21.txt); [ $n -ge $1 ] && break; pgrep -f "motor_palavra.py --seed 21" >/dev/null || { echo PAROU; break; }; sleep 10; done; date; /data/data/com.termux/files/usr/bin/grep -E "PARTIDA|VOTOS|Traceback" logs/seed21.txt | tail -6
