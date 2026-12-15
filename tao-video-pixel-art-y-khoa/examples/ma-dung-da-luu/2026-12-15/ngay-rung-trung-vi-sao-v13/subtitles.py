from pathlib import Path
s=Path('../ngay-rung-trung-vi-sao-v6/render.py').read_text().split('def whoosh(')[0]
def replace(old,new,count=1):
 global s
 assert s.count(old)==count,(old,s.count(old))
 s=s.replace(old,new)
replace("text(166,173,'Tinh trùng có thể đến trước',17)","text(166,169,'Tinh trùng đến trước',20,role='question',style='white-black')",2)
replace("if t>=arrivals[2]:text(166,371,'Tinh trùng có thể sống tới 5 ngày',16,role='note')",
"""if t>=arrivals[2]:
   text(58,338,'Có thể sống',20,role='question',style='white-black',align='left')
   text(58,370,'tới 5 ngày',21,role='question',style='white-black',align='left')""")
replace("if t<ovul:text(166,169,'Trứng sắp được giải phóng',17)","if t<ovul:text(166,169,'Trứng sắp rụng',20,role='question',style='white-black')")
replace("elif t<pickup:text(166,169,'Trứng rời buồng trứng',17)","elif t<pickup:text(166,169,'Trứng rời buồng trứng',20,role='question',style='white-black')")
replace("else:text(166,169,'Trứng đi vào vòi trứng',17)","else:text(166,169,'Trứng vào vòi trứng',20,role='question',style='white-black')")
replace("if t>=ovul+.52:text(166,370,'Trứng có thể thụ tinh trong 12–24 giờ',15,role='note')",
"""if t>=12.7:
   text(58,338,'Có thể thụ tinh',18,role='question',style='white-black',align='left')
   text(58,370,'trong 12–24 giờ',19,role='question',style='white-black',align='left')""")
replace("text(166,172,'Tinh trùng đã chờ trong vòi' if t<fusion else 'Đúng lúc trứng còn khả năng thụ tinh',16)",
        "text(166,169,'Tinh trùng đã chờ sẵn' if t<fusion else 'Gặp trứng đúng lúc',20,role='question',style='white-black')")
replace("if t<fusion:text(166,366,'Trứng vừa rụng',17)",
        """if t<15.72:
   text(58,338,'Có thể thụ tinh',18,role='question',style='white-black',align='left')
   text(58,370,'trong 12–24 giờ',19,role='question',style='white-black',align='left')""")
replace("text(166,367,'Đây là thời điểm thường thuận lợi nhất',15)",
        "text(58,367,'Mốc rụng trứng có thể đổi',16,role='question',style='white-black',align='left')")
assert not any("role='note'" in l and 'text(' in l for l in s.splitlines())
replace('x0=mix(x0,198,end);y0=mix(y0,247,end)','x0=mix(x0,143,end);y0=mix(y0,249,end)')
replace("text(58,367,'Mốc rụng trứng có thể đổi',16,role='question',style='white-black',align='left')",
'''if t>=conclusion+.43:
   text(57,319,'Thường rụng trứng',17,role='question',style='white-black',align='left')
   text(57,346,'khoảng 14 ngày',19,role='question',style='white-black',align='left')
   text(57,372,'trước kỳ kinh tới',17,role='question',style='white-black',align='left')''')

replace(" for j,h in enumerate(arrivals):\n  if t<h:continue",''' glide_zoom=1.03+(.052*len(arrivals))*ease(macro+.12,6.68,t)
 glide_left=max(0,min(W-W/glide_zoom,173-166/glide_zoom))
 for j,h in enumerate(arrivals):
  if t<h-.22:continue''')
replace("  size=1.10 if j==0 else .92\n  full=",'''  size=1.10 if j==0 else .92
  dt=t-h
  runtime=(1.23,1.07,1.15,.93,1.02)[j]
  target=(144,110,131,117,101)[j]
  origin=glide_left-5.3*size+.9
  speed=(103,91,96,87,91)[j]
  if dt<0:
   sx=origin+speed*dt
  elif dt<runtime:
   u=dt/runtime; u2=u*u;u3=u2*u
   sx=(2*u3-3*u2+1)*origin+(u3-2*u2+u)*speed*runtime+(-2*u3+3*u2)*target
   sx+=math.sin(t*2.4+j)*2.4*ease(h+.57,h+runtime,t)
  else:
   sx=target+math.sin(t*2.4+j)*2.4
  if abs(dt)<=.034:
   glides[(j,round(t*FPS))]=round((sx+5.3*size-glide_left)*glide_zoom,3)
  full=''')
replace("  if t-h<.28:streamring(fd,sx-6,sy,t-h,'#f6c990')","  # No entry flash, impact ring or appearance pop.")
replace(" zz=1.03+sum(.052*ease(h-.095,h,t) for h in arrivals)"," zz=glide_zoom")
glides={}
exec(s)
