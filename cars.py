from mesh import *
# The ten little drivers are identifiable from the rear too.
def helmet(i,small=False):
 g=Geo();c=colors[i];s=stripes[i];P=7 if small else 14
 def sphere(x,y,z,w,H,d,col,m=0,k=.77):
  g.ball(x,y,z,w,H,d,col,m,P,4 if small else 8,k)
 sphere(0,0,0,1.23,1.06,1.01,c,2,.72)
 sphere(0,0,.202,1.18,.95,.803,ink,3,.67)
 sphere(0,-.018,.25,1.123,.843,.764,'0c1530',3,.63)
 if not small:
  g.cyl(0,-.48,0,.425,.128,ink,0,None,16)
  g.cyl(0,-.461,0,.437,.084,s,0,None,16)
  g.cube(0,.04,-.496,.427,.15,.035,ink)
  for j in range(3):g.cube(-.123+.123*j,.04,-.518,.071,.075,.02,teal,1)
 for x in [-1,1]:
  with g.move(x*.584,-.021,.002,rz=pi/2):
   g.cyl(0,0,0,.221,.129,ink,3,count=P)
   g.cyl(0,-x*.076,0,.169,.067,c,2,count=P)
   if not small:g.cyl(0,-x*.116,0,.084,.019,s,1,count=P)
 if i==0:
  g.cyl(0,.503,0,.325,.14,'f2981f',2,count=9)
  for j in range(5):
   with g.move(ry=2*pi*j/5):
    g.cyl(0,.643,.223,.137,.281,gold,2,0,5)
    if not small:sphere(0,.787,.222,.066,.066,.066,'ffef6d',1)
 elif i in [1,3,6]:
  for j in [-1,1]:
   with g.move(j*.36,.482,-.05,rz=-j*(.36 if i==1 else .19)):
    if i==6:
     sphere(0,.10,0,.269,.66,.226,c,2)
     if not small:sphere(0,.135,.087,.126,.45,.087,white,1)
    else:
     col=ink if i==1 else c
     g.cyl(0,.022,0,.246,.535,col,2,0,4)
     g.cyl(0,.004,.051,.186,.43,c if i==1 else 'ff8adb',2,0,4)
  if i==6:sphere(.03,.496,.201,.35,.25,.20,'ff3056',2)
 elif i==2:
  with g.move(rx=-.27):
   g.cyl(0,.595,0,.036,.252,ink,0,count=6)
   sphere(0,.782,0,.293,.293,.293,teal,1)
 elif i==4:
  g.add([(0,.459,-.395),(0,.89,-.325),(0,.619,.157),(0,.399,.259)],c,2)
  g.cube(0,.485,-.039,.135,.093,.639,c,2)
  g.beam((0,.87,-.32),(0,.473,.246),.061,s,1)
 elif i==5:
  g.cyl(0,.476,.018,.465,.081,red,2,count=12)
  sphere(0,.517,.009,.774,.312,.723,'f84929',2)
  sphere(0,.476,.346,.769,.069,.644,red,2)
  sphere(0,.67,0,.12,.10,.12,gold,1)
 elif i==7:
  for j in [-1,1]:
   with g.move(j*.333,.442,0,rz=-j*.21):
    sphere(0,.171,0,.198,.551,.183,c,2)
  for j in range(-1,2):sphere(j*.186,.483,.212,.301,.268,.295,'fff2cd',0)
 elif i==8:
  for j in [-1,1]:
   g.beam((0,.784,.01),(j*.208,.51,0),.028,'1a8260',0)
   sphere(j*.19,.56,0,.295,.262,.3,'ff3645',2)
  with g.move(.125,.778,0,rz=.48):sphere(0,0,0,.38,.149,.19,'66dd6b',2)
 else:
  g.cyl(0,.491,.009,.526,.093,ink,2,count=P)
  g.cyl(0,.642,0,.342,.297,'222140',2,.394,P)
  g.cyl(0,.587,0,.369,.088,'f44263',2,count=P)
 return g.bake()
def face(i,expression=0):
 g=Geo()
 for j in [-1,1]:
  with g.move(.217*j,.046,.616,ry=.204*j,rz=(.45*j if expression==1 else 0)):
   if expression==2:
    for sign in [-1,1]:
     g.beam((0,.07,.007),(.10*sign,-.034,0),.03,teal,1)
   elif expression==3:g.cube(0,0,0,.172,.037,.037,teal,1)
   else:
    g.ball(0,0,0,.139,.24 if expression!=4 else .302,.064,teal,1,8,5,.63)
    g.ball(-.02,.057,.031,.049,.061,.019,'fffefe',1,6,4)
 if expression in (1,3):g.cube(0,-.159,.631,.179,.039,.025,teal,1)
 elif expression==4:g.ball(0,-.146,.631,.13,.145,.05,teal,1)
 else:
  for j in [-1,1]:
   with g.move(.055*j,-.15,.632,rz=j*.45):g.cube(0,0,0,.144,.04,.036,teal,1)
 return g.bake()
def wheel(i,small=False):
 g=Geo();k=9 if small else 16
 with g.move(rz=-pi/2):
  g.cyl(0,0,0,.385,.425,'121326',0,count=k)
  if not small:g.cyl(0,0,0,.402,.347,'1e2033',0,count=k)
  for j in (-1,1):
   g.cyl(0,j*.22,0,.277,.04,colors[i],2,count=k)
   g.cyl(0,j*.249,0,.206,.018,'272941',0,count=k)
   if not small:
    for l in range(3):
     with g.move(0,.26*j,0,ry=l*pi/3):g.cube(0,0,0,.40,.025,.054,'a7b8c4',2)
    g.cyl(0,j*.272,0,.081,.036,ink,0,count=6)
 return g.bake()
wh=[(side*.96,.405,z)for z in (-1.071,1.135)for side in (-1,1)]
def chassis(i,small=False):
 g=Geo();c=colors[i];s=stripes[i];dark=tint(c,.59);kind=(0,1,2,0,2,1,0,2,1,0)[i]
 g.hull([(-1.89,.955,.19,.376,.091),(-1.533,1.06,.177,.41,.112),(-.882,.91,.16,.427,.12),(1.267,.873,.143,.444,.16),(1.911,1.04,.194,.365,.07)],ink)
 g.hull([(-1.791,.868,.368,.89,.163),(-1.471,.894,.353,1.046,.151),(-.75,.788,.32,.962,.129),(-.401,.787,.311,.815,.096),(.529,.768,.303,.772,.134),(.936,.734,.314,.801,.121),(1.68,.723,.302,.581,.079),(1.82,.756,.366,.525,.075)],c,2)
 for j in (-1,1):
  g.hull([(-.701,.963,.289,.579,.091),(-.45,1.024,.232,.627,.087),(.442,1.019,.242,.581,.128),(.728,.91,.275,.474,.058)],dark,2) if j>0 else None
  with g.move(j*.74,.582,0):
   g.cube(0,0,0,.487,.271,1.36,c,2)
   g.cube(j*.243,-.036,.001,.029,.078,1.21,s,1)
   if not small:
    for k in [-1,1]:
     g.cube(j*.253,.042,k*.161,.027,.113,.082,ink)
    with g.move(j*.269,-.009,-.298,ry=-j*pi/2):g.card(0,0,0,.418,.418,'num'+str(i))
  for z1 in [-1.07,1.135]:
   if kind!=0 or z1<0:g.cube(.921*j,.834,z1,.491,.091,.609,c,2)
  g.cube(.809*j,.391,1.666,.576,.105,.406,c if kind!=2 else s,2)
  g.cube(1.086*j,.414,1.654,.084,.287,.51,ink)
  g.cube(.542*j,.476,1.817,.34,.094,.058,'fffeb0',1)
  g.cube(.618*j,.673,-1.802,.341,.174,.089,ink)
  g.cube(.618*j,.668,-1.852,.298,.101,.032,'ff203b',1)
  if not small:g.cube(.618*j,.688,-1.878,.25,.029,.023,'ffd2a2',1)
  if not small:
   with g.move(.525*j,.35,-1.799,rx=-pi/2):
    g.cyl(0,0,0,.144,.308,'8194a9',2,count=10)
    g.cyl(0,.152,0,.107,.036,'14122e',1,count=10)
    g.cyl(0,.172,0,.063,.012,'ff962a',1,count=10)
   g.beam((.584*j,.762,.51),(.994*j,1.,.538),.04,ink)
   g.cube(j*1.042,1.023,.512,.262,.149,.153,c,2)
   g.cube(j*1.042,1.024,.432,.233,.119,.029,'ade9f9',3)
 g.cube(0,.693,-1.821,.841,.235,.07,'f1f3e3')
 g.card(0,.694,-1.862,.786,.213,'id'+str(i))
 g.cube(0,.827,-.085,1.123,.258,1.329,ink)
 g.cube(0,1.028,-.55,.917,.529,.255,'222440',0)
 g.cube(0,1.147,-.689,.825,.085,.068,s,0)
 g.cube(0,1.106,-.793,.664,.101,.134,ink)
 g.ball(0,1.031,-.042,.885,.79,.742,c,2,9,5)
 for j in [-1,1]:
  g.beam((j*.31,1.12,-.121),(j*.328,1.074,.448),.108,'292640',0)
  g.ball(j*.301,1.082,.42,.248,.229,.235,s,0,8,5)
  g.cube(j*.42,1.032,-1.539,.101,.537,.146,ink)
  g.cube(j*.917,1.258,-1.57,.064,.347,.522,c,2)
  if kind==1:g.cube(j*.921,1.398,-1.56,.094,.09,.499,s,1)
  g.add([(j*.09,.82,.9),(j*.19,.82,.9),(j*.19,.588,1.666),(j*.09,.588,1.666)],s,1,n=(0.,1.,.2))
 g.cube(0,1.258,-1.556,1.795,.155,.414,ink)
 g.cube(0,1.352,-1.546,1.794,.055,.412,c,2)
 g.card(0,1.283,-1.769,1.535,.204,'id'+str(i))
 if not small:
  with g.move(0,1.388,-1.551,rx=pi/2):g.card(0,0,0,1.492,.326,'id'+str(i))
  with g.move(0,.686,1.37,rx=1.283):g.card(0,0,0,.432,.432,'num'+str(i))
  g.beam((-.26,1.04,.412),(.265,1.04,.412),.041,ink)
  g.cube(0,.963,.622,.43,.127,.076,'161326')
 return g.bake()
def wheelpos(x,z):return np.array([x,.405,z])
def test():
 for i in range(10):print(i,len(chassis(i))//3,len(helmet(i))//3,len(wheel(i))//3)
if __name__=='__main__':test()
