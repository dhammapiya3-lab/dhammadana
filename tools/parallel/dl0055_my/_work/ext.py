import fitz,sys,os
for v in (1,2):
    d=fitz.open(f'/home/claude/src/dl0055/z/v{v}.pdf'); os.makedirs(f'img{v}',exist_ok=True)
    for i,p in enumerate(d):
        im=p.get_images()
        fn=f'img{v}/{i+1:03d}.png'
        if len(im)==1:
            pix=fitz.Pixmap(d,im[0][0])
            if pix.n>3 or pix.alpha: pix=fitz.Pixmap(fitz.csRGB,pix)
            pix.save(fn)
        else:
            p.get_pixmap(dpi=300).save(fn)
    print(v,len(d))
