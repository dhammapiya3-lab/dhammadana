# unz.sh zip : 컴퓨터에서 가져온 zip 을 g/mNNMM.jpg 로
cd /home/claude/w; rm -rf z/*; unzip -qo "/mnt/user-data/uploads/Downloads/$1" -d z; for f in z/*.jpg; do b=$(basename $f .jpg); case $b in [0-9]*) cp $f g/m${b/-/}.jpg;; *) cp $f g/$b.jpg;; esac; done; ls z
