import zipfile,re,sys,time,os
p=f'/mnt/user-data/uploads/Downloads/{sys.argv[1]}'
for t in range(20):
  if os.path.exists(p):break
  time.sleep(1)
z=zipfile.ZipFile(p);L=[]
for i in z.infolist():
  assert re.fullmatch(r'\d{3}_\d\d\.jpg',i.filename);open('gem/'+i.filename,'wb').write(z.read(i));L.append(i.filename[:6])
print(*L)
