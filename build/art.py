"""Build the decorative landscape and application icon from vector primitives."""
from pathlib import Path
from math import sin,cos,pi
import random,io,math
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1]
web=root/'app/web'
rng=random.Random(210)
U=rng.uniform
s=['''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="310" viewBox="0 0 1080 310" fill="none">
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#9bdeff"/><stop offset=".31" stop-color="#daeefe"/><stop offset=".61" stop-color="#ffcedd"/><stop offset=".85" stop-color="#ffe9e4"/></linearGradient>
<linearGradient id="water" x2="0" y2="1"><stop stop-color="#f9d8e1"/><stop offset=".43" stop-color="#d3ebff"/><stop offset="1" stop-color="#93c9f1"/></linearGradient>
<linearGradient id="cloud" x1="0" x2="1" y2=".4"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".59" stop-color="#fff8fe"/><stop offset="1" stop-color="#ffdae6"/></linearGradient>
<linearGradient id="fade"><stop stop-color="#eef8ff"/><stop offset=".34" stop-color="#eef8ff" stop-opacity=".995"/><stop offset=".48" stop-color="#eef8ff" stop-opacity=".77"/><stop offset=".68" stop-color="#eef8ff" stop-opacity="0"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#fff9ed"/><stop offset="1" stop-color="#fff9ed" stop-opacity="0"/></radialGradient>
<linearGradient id="sun" x2="0" y2="1"><stop stop-color="#fffefa"/><stop offset="1" stop-color="#ffe7df"/></linearGradient>
</defs><path fill="url(#sky)" d="M0 0h1080v310H0z"/><circle cx="835" cy="132" r="150" fill="url(#glow)"/>
<circle cx="835" cy="132" r="47" fill="url(#sun)"/>''']
def path(d,c,op=1):s.append(f'<path d="{d}" fill="{c}" opacity="{op}"/>')
for x,y,w in [(635,55,160),(901,38,150),(504,29,132),(805,80,214),(516,107,175),(663,95,90),(916,18,115),(924,62,185),(803,126,146),(623,79,87)]:
 path(f'M{x} {y}q{w*.28:.0f} -3 {w*.42:.0f} -6t{w*.27:.0f} 2l{w*.31:.0f} 2z','url(#cloud)',.65)
for x,y,k in [(704,55,.92),(747,78,.56),(774,48,.66),(726,67,.48),(958,90,.42)]:
 s.append(f'<path transform="translate({x} {y}) scale({k})" stroke="#3d6791" stroke-linecap="round" stroke-width="1.9" d="M-9 -3Q-3 -3 0 2Q4 -4 10 -6"/>')
def ridge(pts,c,noise=1,low=242):
 def sub(a,b):
  x,y=a;u,v=b
  if u-x<=3:return [a]
  m=((x+u)/2,(y+v)/2+U(-1,1)*(u-x)**.68*noise*.3)
  return sub(a,m)+sub(m,b)
 p=[]
 for a,b in zip(pts,pts[1:]):p+=sub(a,b)
 p+=[pts[-1]]
 path('M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in p)+f' L{pts[-1][0]} {low} {pts[0][0]} {low}z',c)
 return p
ridge([(320,159),(568,122),(657,141),(712,113),(749,125),(787,151),(829,166),(881,148),(939,100),(982,128),(1055,96),(1082,122)],'#f8b8cf',1)
ridge([(311,120),(537,134),(610,140),(672,117),(739,145),(781,152),(825,182),(884,154),(939,141),(990,116),(1046,125),(1085,91)],'#dcaecb',1.25)
ridge([(308,96),(563,157),(609,115),(647,137),(710,154),(740,168),(789,176),(844,192),(886,172),(948,161),(1027,112),(1084,94)],'#abbcde',1)
ridge([(344,96),(503,136),(596,144),(688,176),(772,188),(811,205),(842,210),(941,174),(1007,147),(1091,131)],'#82b5dd',.73)
path('M310 200h780v130H310z','url(#water)')
for j in range(214):
 y=U(201,311);x=U(563,1092);w=U(4,80)
 path(f'M{x:.1f} {y:.1f}l{w:.1f} -.7 -8 1.4z',rng.choice(['#fff','#e6f4ff','#7caadc','#fec6db']),.44)
for j in range(87):
 y=U(201,298);x=835+U(-.6,.6)*(y-165);w=U(7,54)
 path(f'M{x-w/2:.1f} {y:.1f}h{w:.1f}l-3 1.4z','#fff8ee',.88)
def trees(p,c,h):
 for x,y in p:
  if rng.random()<.12:continue
  k=h*U(.23,1.14)
  if rng.random()<.12:k*=1.5
  s.append(f'<path fill="{c}" transform="translate({x:.1f},{y+2:.1f}) scale({k/30:.2f})" d="M0 -30L-3 -19L-1.8 -20L-4.7 -12L-2.6 -13L-6 -5L-3 -6L-7 1H7L3 -6L6 -5L3 -13L5 -12L2 -20L3 -19Z"/>')
p=ridge([(441,132),(589,167),(641,189),(679,194),(755,216)],'#609ac7',.43,216);trees(p[:-22],'#609ac7',12)
p=ridge([(899,217),(958,193),(991,183),(1050,158),(1085,173)],'#5c96bc',.68,217);trees(p[19:],'#5c96bc',12)
p=ridge([(430,173),(559,196),(597,211),(673,226),(717,249)],'#477fa9',.8,249);trees(p[:-12],'#477fa9',20)
p=ridge([(878,261),(1002,209),(1044,196),(1084,165)],'#3d789e',.6,262);trees(p[14:],'#3d789e',24)
p=ridge([(910,290),(955,274),(1007,247),(1082,237)],'#205377',.6,290);trees(p[8:],'#205377',34)
p=ridge([(860,316),(972,297),(1042,276),(1084,243)],'#1c466c',.58,325);trees(p[48:],'#1c466c',71)
p=ridge([(419,185),(581,215),(625,256),(674,270),(753,312)],'#32698e',1,317);trees(p[:-27],'#32698e',33)
p=ridge([(369,204),(510,241),(597,284),(662,311)],'#275673',.66,317);trees(p[:-31],'#275673',73)
for x,y in [(974,263),(986,247),(1038,277),(546,264),(563,258),(581,265),(601,275),(1024,303),(996,286),(958,300)]:
 for j in range(38):
  r=U(1,5)
  s.append(f'<circle cx="{x+U(-22,22):.1f}" cy="{y+U(-11,15):.1f}" r="{r:.1f}" fill="{rng.choice(["#f7aac7","#fdbfd2","#e38aaf","#fadbe0"])}"/>')
path('M0 0H1080V310H0Z','url(#fade)')
(web/'horizon.svg').write_text('\n'.join(s)+'</svg>',encoding='utf8')
im=Image.new('RGBA',(512,512),(0,0,0,0));g=ImageDraw.Draw(im)
g.rounded_rectangle((20,20,492,492),112,'#f5fcff')
for coords,col in [([(70,215),(40,84),(156,56),(202,153),(310,370),(381,457),(443,335),(462,284)],'#247fb6'), ([(60,222),(117,490),(208,371),(256,255),(319,147),(394,44),(449,166),(435,251)],'#ef89af')]:
 pts=[]
 for j in range(100):
  t=j/99
  x,y=[sum(math.comb(7,i)*(1-t)**(7-i)*t**i*coords[i][axis] for i in range(8)) for axis in range(2)]
  pts.append((x,y))
 g.line(pts,col,66,joint='curve')
 for x,y in [pts[-1],pts[0]]:g.ellipse((x-32,y-32,x+32,y+32),col)
im.save(root/'build'/'ZCL.ico',sizes=[(i,i) for i in [16,24,32,48,64,128,256]])

