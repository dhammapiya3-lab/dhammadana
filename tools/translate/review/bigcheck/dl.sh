cd /tmp
while read k i; do mkdir -p big/${k%/*} orig/${k%/*}
[ -s big/$k.jpg ] || curl -sf -o big/$k.jpg "https://files.dhammadana.kr/storybooks/Mahasi/${k%/*}/big/${k#*/}.jpg?r=$RANDOM"
[ -s orig/$k.jpg ] || { curl -sf -o orig/$k.jpg "https://dharma-storybooks.net/Mahasi/$i"; sleep 0.3; }
done < orig/urls
