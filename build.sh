set -e
N=$(python3 ep.py count);P=$(nproc);[ $P -gt 4 ] && P=4;pids="";: > l.txt
for i in $(seq 0 $((P-1)));do python3 ep.py $((N*i/P)) $((N*(i+1)/P)) p$i.mp4 & pids="$pids $!";echo "file p$i.mp4" >> l.txt;done
for q in $pids;do wait $q;done
ffmpeg -y -v error -f concat -i l.txt -c copy v.mp4
ffmpeg -y -v error -i v.mp4 -i vo.wav -i bed.wav -filter_complex "[1]aresample=48000,highpass=f=75,equalizer=f=220:t=q:w=1:g=2,equalizer=f=3800:t=q:w=1.2:g=3,acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=2,pan=stereo|c0=c0|c1=c0,volume=1.25[v];[v][2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest "$1"
