"""Единый источник редактируемых diagrams.net XML и растровых копий (Inkscape)."""
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
import subprocess, tempfile, math
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"docs"/"diagrams"/"raw"; PNG=ROOT/"docs"/"diagrams"/"png"
RAW.mkdir(parents=True,exist_ok=True);PNG.mkdir(parents=True,exist_ok=True)
INK="#21384a"; LINE="#506a7d"; BLUE="#e9f1f8"; TEAL="#e6f5f2"; GOLD="#fff3dc"; RED="#fcebea"; WHITE="#ffffff"
class Diagram:
    def __init__(self,name,title,w,h):
        self.name=name;self.title=title;self.w=w;self.h=h;self.nodes={};self.edges=[];self.bg=[];self.notes=[]
    def node(self,i,label,x,y,w,h,shape="box",fill=BLUE,stroke=LINE,fs=16):
        self.nodes[i]=dict(label=label,x=x,y=y,w=w,h=h,shape=shape,fill=fill,stroke=stroke,fs=fs);return i
    def frame(self,label,x,y,w,h,fill="#f7fafc"):
        self.bg.append((label,x,y,w,h,fill))
    def note(self,label,x,y,fs=14):
        self.notes.append((label,x,y,fs))
    def e(self,a,b,points=None,label="",kind="arrow",labelpos=None):
        self.edges.append((a,b,points,label,kind,labelpos))
    def port(self,i,side):
        n=self.nodes[i];x,y,w,h=[n[k] for k in ("x","y","w","h")]
        return {"L":(x,y+h/2),"R":(x+w,y+h/2),"T":(x+w/2,y),"B":(x+w/2,y+h)}[side]
    def path(self,a,b,points):
        if points:
            start,way,end=points[0],points[1:-1],points[-1]
            return [start,*way,end]
        na,nb=self.nodes[a],self.nodes[b]
        dx=(nb["x"]+nb["w"]/2)-(na["x"]+na["w"]/2)
        dy=(nb["y"]+nb["h"]/2)-(na["y"]+na["h"]/2)
        if abs(dx)>=abs(dy):
            p,q=self.port(a,"R" if dx>0 else "L"),self.port(b,"L" if dx>0 else "R")
            return [p,q] if p[1]==q[1] else [p,((p[0]+q[0])/2,p[1]),((p[0]+q[0])/2,q[1]),q]
        p,q=self.port(a,"B" if dy>0 else "T"),self.port(b,"T" if dy>0 else "B")
        return [p,q] if p[0]==q[0] else [p,(p[0],(p[1]+q[1])/2),(q[0],(p[1]+q[1])/2),q]
    def save(self):
        mx=ET.Element("mxfile",host="app.diagrams.net",compressed="false")
        d=ET.SubElement(mx,"diagram",id=self.name,name=self.title)
        m=ET.SubElement(d,"mxGraphModel",page="1",pageWidth=str(self.w),pageHeight=str(self.h),grid="1",gridSize="10",background=WHITE)
        root=ET.SubElement(m,"root");ET.SubElement(root,"mxCell",id="0");ET.SubElement(root,"mxCell",id="1",parent="0")
        def cell(i,label,x,y,w,h,style):
            c=ET.SubElement(root,"mxCell",id=i,value=label,style=style,vertex="1",parent="1")
            ET.SubElement(c,"mxGeometry",x=str(x),y=str(y),width=str(w),height=str(h),attrib={"as":"geometry"})
        svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}"><rect width="100%" height="100%" fill="white"/>',
             f'<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9 z" fill="{LINE}"/></marker><marker id="open" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9" fill="none" stroke="{LINE}"/></marker><marker id="tri" markerWidth="12" markerHeight="12" refX="11" refY="6" orient="auto"><path d="M0 0 L12 6 L0 12 z" fill="white" stroke="{LINE}"/></marker></defs>']
        def txt(x,y,s,fs=16,anchor="middle",bold=False):
            return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{fs}" fill="{INK}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{escape(s)}</text>'
        for j,(label,x,y,w,h,fill) in enumerate(self.bg):
            cell("frame"+str(j),label,x,y,w,h,f"rounded=0;whiteSpace=wrap;html=0;verticalAlign=top;align=left;spacing=12;fontStyle=1;fontSize=16;fillColor={fill};strokeColor=#acbbc7;")
            svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="#acbbc7"/>')
            svg.append(txt(x+12,y+24,label,16,"start",True))
        # edges below shapes; mxGraph reorders based on source and target references
        for k,(a,b,pts,label,kind,lp) in enumerate(self.edges):
            pth=self.path(a,b,pts)
            start,end=pth[0],pth[-1];n1,n2=self.nodes[a],self.nodes[b]
            exitx=(start[0]-n1["x"])/n1["w"];exity=(start[1]-n1["y"])/n1["h"]
            entryx=(end[0]-n2["x"])/n2["w"];entryy=(end[1]-n2["y"])/n2["h"]
            endarrow={"arrow":"block","msg":"open","association":"none","inherit":"block","realize":"block","dependency":"open"}.get(kind,"block")
            dashed=kind in ("msg","realize","dependency")
            st=f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=0;strokeColor={LINE};strokeWidth=1.8;endArrow={endarrow};endFill={0 if kind in ('msg','inherit','realize','dependency') else 1};dashed={int(dashed)};fontSize=14;labelBackgroundColor=#ffffff;exitX={exitx};exitY={exity};entryX={entryx};entryY={entryy};"
            c=ET.SubElement(root,"mxCell",id="edge"+str(k),value=label,style=st,edge="1",parent="1",source=a,target=b)
            g=ET.SubElement(c,"mxGeometry",relative="1",attrib={"as":"geometry"})
            if len(pth)>2:
                ar=ET.SubElement(g,"Array",attrib={"as":"points"})
                for x,y in pth[1:-1]:ET.SubElement(ar,"mxPoint",x=str(x),y=str(y))
            marker={"arrow":"arrow","msg":"open","inherit":"tri","realize":"tri","dependency":"open"}.get(kind)
            svg.append(f'<polyline points="{" ".join(f"{x},{y}" for x,y in pth)}" fill="none" stroke="{LINE}" stroke-width="1.8" stroke-linejoin="round"'+(' stroke-dasharray="7 5"' if dashed else '')+(f' marker-end="url(#{marker})"' if marker else '')+'/>')
            if label:
                x,y=lp or ((pth[0][0]+pth[-1][0])/2,(pth[0][1]+pth[-1][1])/2-9)
                width=max(24,len(label)*7.5)
                svg.append(f'<rect x="{x-width/2-3}" y="{y-15}" width="{width+6}" height="19" fill="white" rx="2"/>')
                svg.append(txt(x,y,label,14,bold=True))
        for i,n in self.nodes.items():
            label,x,y,w,h,shape,fill,stroke,fs=[n[k] for k in ("label","x","y","w","h","shape","fill","stroke","fs")]
            base=f"whiteSpace=wrap;html=0;fillColor={fill};strokeColor={stroke};fontColor={INK};fontSize={fs};strokeWidth=1.7;"
            if shape=="diamond":st=base+"shape=rhombus;"; svg.append(f'<polygon points="{x+w/2},{y} {x+w},{y+h/2} {x+w/2},{y+h} {x},{y+h/2}" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>')
            elif shape in ("circle","end","event","final"):
                st=base+"shape=ellipse;"+("strokeWidth=3.2;" if shape=="end" else "shape=doubleEllipse;" if shape=="event" else "")
                svg.append(f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w/2}" ry="{h/2}" fill="{fill}" stroke="{stroke}" stroke-width="{3.2 if shape=="end" else 1.8}"/>')
                if shape=="final":
                    st=base+"shape=doubleEllipse;fillColor=#ffffff;strokeWidth=2;"
                    svg.append(f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w/2-6}" ry="{h/2-6}" fill="{INK}" stroke="{INK}"/>')
                if shape=="event":
                    svg.append(f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w/2-4}" ry="{h/2-4}" fill="none" stroke="{stroke}" stroke-width="1.3"/>')
            elif shape=="class":
                st=base+"rounded=0;align=left;spacing=12;verticalAlign=top;"
                svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{WHITE}" stroke="{stroke}" rx="3" stroke-width="1.5"/>')
                lines=label.split("\n");svg.append(f'<rect x="{x+1}" y="{y+1}" width="{w-2}" height="32" fill="{fill}"/>')
                svg.append(txt(x+w/2,y+22,lines[0],fs,bold=True))
                for j,l in enumerate(lines[1:]):svg.append(txt(x+11,y+52+j*21,l,fs-1,"start"))
                header=escape(lines[0]); body="<br>".join(escape(l) for l in lines[1:])
                html=f'<div style="text-align:center;font-weight:bold;background-color:{fill};padding:6px;border-bottom:1px solid {stroke}">{header}</div><div style="text-align:left;padding:8px;line-height:1.35">{body}</div>'
                cell(i,html,x,y,w,h,base.replace("html=0","html=1").replace(f"fillColor={fill}", "fillColor=#ffffff")+"rounded=0;verticalAlign=top;align=left;spacing=0;");continue
            elif shape=="start" or shape=="pill":
                st=base+"rounded=1;arcSize=45;";svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>')
            elif shape=="io":
                st=base+"shape=parallelogram;";svg.append(f'<polygon points="{x+18},{y} {x+w},{y} {x+w-18},{y+h} {x},{y+h}" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>')
            elif shape=="text":
                st=base+"text;strokeColor=none;fillColor=none;"
            else:
                st=base+"rounded=1;arcSize=12;";svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>')
            cell(i,label,x,y,w,h,st)
            lines=label.split("\n");dy=fs*1.3
            for j,l in enumerate(lines):svg.append(txt(x+w/2,y+h/2+(j-(len(lines)-1)/2)*dy+fs*.34,l,fs,bold=shape in ("diamond","pill","start")))
        for j,(label,x,y,fs) in enumerate(self.notes):
            cell("note"+str(j),label,x,y-20,max(120,len(label)*fs*.62),26,f"text;html=0;strokeColor=none;fillColor=none;align=left;fontSize={fs};fontColor={INK};")
            svg.append(txt(x,y,label,fs,"start"))
        # keep edges after vertices in drawio for correctly resolved terminals
        children=list(root)
        for c in children:
            if c.get("edge")=="1":root.remove(c);root.append(c)
        ET.indent(mx)
        ET.ElementTree(mx).write(RAW/(self.name+".drawio"),encoding="utf-8",xml_declaration=True)
        svg.append("</svg>")
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"diagram.svg";path.write_text("\n".join(svg),encoding="utf8")
            subprocess.run(["inkscape",str(path),"--export-type=png","--export-filename="+str(PNG/(self.name+".png")),"--export-width="+str(self.w*2)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

def asis():
    d=Diagram("03_bpmn_as_is","AS-IS · Обслуживание компании",1770,655)
    d.frame("ПОСЕТИТЕЛИ (внешний участник)",35,25,1700,65,"#f0f3f5")
    d.frame("АНТИКАФЕ · Администратор",35,130,1700,490)
    n=d.node
    n("start","✉",88,260,46,46,"circle",TEAL,fs=23);n("check","Проверить столы\nвручную",180,246,175,76)
    n("gate","X",400,242,84,84,"diamond",GOLD,fs=24); n("refuse","Сообщить\nоб отказе",530,165,165,72,fill=RED)
    n("fail","",740,183,36,36,"end",RED)
    n("open","Записать вход,\nтариф и стол",530,246,170,76)
    n("wait","✉",748,260,46,46,"event",TEAL,fs=23)
    n("endtime","Записать\nвремя выхода",840,246,170,76)
    n("calc","Рассчитать\nстоимость вручную",1055,246,190,76)
    n("pay","Принять\nоплату",1290,246,150,76);n("paid","X",1480,242,84,84,"diamond",GOLD,fs=24)
    n("retry","Предложить\nповторить оплату",1290,390,150,76)
    n("close","Закрыть запись,\nосвободить стол",1460,460,200,76,fill=TEAL);n("ok","",1685,478,36,36,"end",TEAL)
    n("guest","",88,56,46,18,"text");n("guest2","",748,56,46,18,"text");n("guest3","",1290,56,150,18,"text");n("guestfail","",530,56,165,18,"text")
    d.e("guest","start",[(111,74),(111,260)],"Запрос", "msg",(155,113))
    d.e("start","check");d.e("check","gate");d.e("gate","refuse",[(442,242),(442,201),(530,201)],"Нет",labelpos=(485,193))
    d.e("refuse","fail");d.e("refuse","guestfail",[(612,165),(612,74)],"Отказ","msg",(680,120))
    d.e("gate","open",label="Да");d.e("open","wait");d.e("guest2","wait",[(771,74),(771,260)],"Выход", "msg",(812,145))
    d.e("wait","endtime");d.e("endtime","calc");d.e("calc","pay");d.e("guest3","pay",[(1365,74),(1365,246)],"Оплата","msg",(1410,145))
    d.e("pay","paid");d.e("paid","retry",[(1522,326),(1522,428),(1440,428)],"Нет",labelpos=(1480,416))
    d.e("retry","pay",[(1365,390),(1365,322)],"Повтор",labelpos=(1420,356))
    d.e("paid","close",[(1564,284),(1638,284),(1638,460)],"Да",labelpos=(1600,276));d.e("close","ok")
    d.note("X — исключающий шлюз. Пунктир — сообщение между участниками.",60,598)
    d.note("Промежуточное событие: запрос завершения посещения.",740,345)
    d.save()
def tobe():
    d=Diagram("04_bpmn_to_be","TO-BE · Учёт посещения",1780,805)
    d.frame("ПОСЕТИТЕЛИ (внешний участник)",32,25,1716,68,"#f0f3f5")
    d.frame("АНТИКАФЕ · Администратор",32,125,1716,345,"#f8fafc")
    d.frame("АНТИКАФЕ · Программная система",32,470,1716,300,"#f2faf8")
    n=d.node
    n("start","✉",82,210,48,48,"circle",TEAL,fs=23)
    n("input","Ввести размер\nгруппы и тариф",165,195,170,78)
    n("select","Подобрать\nсвободный стол",365,545,175,78,fill=TEAL)
    n("gateway","X",586,542,84,84,"diamond",GOLD,fs=24)
    n("refuse","Сообщить\nоб отказе",550,195,175,78,fill=RED);n("fail","",772,217,34,34,"end",RED)
    n("open","Зарегистрировать\nпосещение",720,545,185,78,fill=TEAL)
    n("wait","✉",942,210,48,48,"event",TEAL,fs=23)
    n("leave","Зафиксировать\nвыход",1030,195,170,78)
    n("calc","Рассчитать сумму,\nзафиксировать счёт",1030,545,180,78,fill=TEAL)
    n("pay","Принять оплату",1240,195,160,78)
    n("gate","X",1450,192,84,84,"diamond",GOLD,fs=24)
    n("retry","Предложить\nповторную оплату",1360,345,175,76)
    n("confirm","Подтвердить оплату,\nосвободить стол",1450,545,200,78,fill=TEAL)
    n("end","",1685,566,38,38,"end",TEAL)
    for i,x,w in [("guest",82,48),("guest2",942,48),("guest3",1240,160),("guestfail",550,175)]:
        n(i,"",x,55,w,22,"text")
    d.e("guest","start",[(106,77),(106,210)],"Запрос","msg",(153,111));d.e("start","input")
    d.e("input","select",[(250,273),(250,584),(365,584)])
    d.e("select","gateway")
    d.e("gateway","refuse",[(628,542),(628,273)],"Нет",labelpos=(651,405))
    d.e("refuse","fail");d.e("refuse","guestfail",[(637.5,195),(637.5,77)],"Отказ","msg",(685,150))
    d.e("gateway","open",label="Да")
    d.e("open","wait",[(905,584),(966,584),(966,258)])
    d.e("guest2","wait",[(966,77),(966,210)],"Выход","msg",(1015,150));d.e("wait","leave")
    d.e("leave","calc",[(1115,273),(1115,545)])
    d.e("calc","pay",[(1210,584),(1320,584),(1320,273)])
    d.e("guest3","pay",[(1320,77),(1320,195)],"Оплата","msg",(1370,150));d.e("pay","gate")
    d.e("gate","retry",[(1492,276),(1492,345)],"Нет",labelpos=(1520,311))
    d.e("retry","pay",[(1360,383),(1320,383),(1320,273)],"Повтор",labelpos=(1280,362))
    d.e("gate","confirm",[(1534,234),(1645,234),(1645,545)],"Да",labelpos=(1590,225));d.e("confirm","end")
    d.note("Состояние «ожидает оплаты» сохраняется при отказе платежа; стол не освобождается.",68,700)
    d.note("В симуляции оплата успешна сразу; программное ядро не подключено к кассе.",68,735)
    d.save()
def er(physical=False):
    d=Diagram("12_physical_er" if physical else "05_logical_er","Физическая модель PostgreSQL" if physical else "Логическая модель данных",1420,770)
    n=d.node
    if physical:
        names=[
        ("t","cafe_table\nPK table_id: integer\ncapacity: integer",55,315,275,122),
        ("tar","tariff\nPK tariff_id: text\ntitle: text\nrate_kop: integer\ncap_kop: integer NULL",55,65,275,158),
        ("r","visit_request\nPK request_id: bigint\narrival_at: timestamptz\nguest_count: integer\nFK tariff_id: text\nstatus: text",420,65,305,180),
        ("v","visit\nPK visit_id: bigint\nUQ FK request_id: bigint\nFK table_id: integer\nstarted_at: timestamptz\nended_at: timestamptz NULL\nbilled_minutes: integer NULL\nrate_kop, cap_kop: integer\namount_kop: bigint NULL\nstatus: text",420,325,350,268),
        ("p","payment\nPK payment_id: bigint\nUQ FK visit_id: bigint\npaid_at: timestamptz\namount_kop: bigint\nmethod: text",965,325,330,180)]
    else:
        names=[
        ("t","Стол\nPK Идентификатор\nВместимость",55,310,275,125),
        ("tar","Тариф\nPK Код тарифа\nНаименование\nСтавка за минуту\nПредел стоимости",55,65,275,160),
        ("r","Заявка\nPK Номер заявки\nВремя обращения\nЧисло гостей\nFK Код тарифа\nСостояние",420,65,305,185),
        ("v","Посещение\nPK Номер посещения\nFK Номер заявки\nFK Номер стола\nВход, выход\nОплачиваемые минуты\nСтавка, предел (снимок)\nСумма, состояние",420,325,350,230),
        ("p","Оплата\nPK Номер оплаты\nFK Номер посещения\nВремя оплаты\nСумма\nСпособ",965,325,330,185)]
    for i,l,x,y,w,h in names:n(i,l,x,y,w,h,"class",TEAL if i in ("v","p") else BLUE,fs=17)
    d.e("tar","r",[(330,145),(420,145)],"1 : 0..*",kind="association",labelpos=(375,136))
    d.e("r","v",[(572.5,245 if physical else 250),(572.5,325)],"1 : 0..1",kind="association",labelpos=(630,289))
    d.e("t","v",[(330,376),(420,376)],"1 : 0..*",kind="association",labelpos=(375,367))
    d.e("v","p",[(770,420),(965,420)],"1 : 0..1",kind="association",labelpos=(868,410))
    d.note("PK — первичный ключ   FK — внешний ключ   UQ — уникальность",55,660,15)
    d.note("Незавершённые посещения: один стол может принадлежать не более чем одному активному посещению.",55,700,15)
    d.save()
def selection():
    d=Diagram("06_table_selection","Алгоритм выбора стола",1050,960)
    n=d.node
    n("s","Начало",425,36,200,55,"start",TEAL)
    n("i","Ввести столы, размер группы,\nстратегию, занятые столы",345,124,360,75,"io")
    n("init","Выбранный стол = NULL; i = 0",345,235,360,64)
    n("loop","i < m?",450,342,150,98,"diamond",GOLD)
    n("ok","Стол i свободен\nи вместимость ≥ размер?",405,491,240,120,"diamond",GOLD,fs=14)
    n("cmp","First Fit?",455,655,140,80,"diamond",GOLD)
    n("ret","Вернуть стол i",710,663,220,63,"io",TEAL)
    n("best","Обновить выбор, если первый\nкандидат или лучше по стратегии",300,785,450,69,fill=TEAL)
    n("inc","i = i + 1",97,642,160,64)
    n("out","Вернуть выбранный стол\n(NULL — отказ)",720,356,275,70,"io",TEAL)
    n("end1","Конец",755,775,130,50,"start",TEAL);n("end2","Конец",780,475,130,50,"start",TEAL)
    for a,b in [("s","i"),("i","init"),("init","loop"),("loop","ok"),("ok","cmp"),("cmp","ret"),("cmp","best"),("ret","end1"),("out","end2")]:d.e(a,b)
    # labels on explicit links
    d.edges=[e for e in d.edges if (e[0],e[1]) not in [("loop","ok"),("ok","cmp"),("cmp","ret"),("cmp","best")]]
    d.e("loop","ok",label="Да",labelpos=(548,466)); d.e("loop","out",label="Нет",labelpos=(655,383))
    d.e("ok","cmp",label="Да",labelpos=(548,635)); d.e("ok","inc",[(405,551),(177,551),(177,642)],"Нет",labelpos=(280,542))
    d.e("cmp","ret",label="Да",labelpos=(655,685)); d.e("cmp","best",label="Нет",labelpos=(552,760))
    d.e("best","inc",[(300,819),(177,819),(177,706)])
    d.e("inc","loop",[(97,674),(65,674),(65,391),(450,391)])
    d.save()
def billing():
    d=Diagram("07_billing","Расчёт стоимости",920,820)
    n=d.node
    n("s","Начало",355,30,210,56,"start",TEAL)
    n("i","Время входа, выхода,\nразмер группы, тариф",285,122,350,70,"io")
    n("valid","Данные\nкорректны?",360,230,200,106,"diamond",GOLD)
    n("err","Сообщить об ошибке",660,250,215,64,"io",RED)
    n("m","m = выход − вход\n(целые минуты)",295,380,330,65)
    n("price","Стоимость на гостя = m × rate",270,493,380,65)
    n("cap","Есть предел?",360,600,200,92,"diamond",GOLD)
    n("min","Стоимость = min(стоимость, cap)",35,610,282,66,fs=14)
    n("sum","Сумма = стоимость × число гостей",600,610,290,66,fill=TEAL,fs=14)
    n("out","Вернуть сумму в копейках",599,730,293,50,"start",TEAL)
    n("end","Конец",690,360,150,48,"start",TEAL)
    for a,b in [("s","i"),("i","valid"),("valid","m"),("valid","err"),("err","end"),("m","price"),("price","cap"),("cap","min"),("cap","sum"),("sum","out")]:d.e(a,b)
    d.edges=[e for e in d.edges if (e[0],e[1]) not in [("valid","m"),("valid","err"),("cap","min"),("cap","sum")]]
    d.e("valid","m",label="Да",labelpos=(485,358));d.e("valid","err",label="Нет",labelpos=(608,275))
    d.e("cap","min",label="Да",labelpos=(337,637));d.e("cap","sum",label="Нет",labelpos=(580,637))
    d.e("min","sum",[(176,676),(176,705),(570,705),(570,660),(600,660)])
    d.save()
def sim():
    d=Diagram("08_event_simulation","Дискретно-событийная модель",1160,1020)
    n=d.node
    n("start","Начало",465,25,230,51,"start",TEAL)
    n("init","Загрузить и отсортировать заявки;\nочередь уходов пуста, выручка = 0",365,110,430,78)
    n("more","Есть следующая\nзаявка?",480,228,200,110,"diamond",GOLD)
    n("due","Есть уход ≤\nвремени заявки?",480,382,200,105,"diamond",GOLD)
    n("depart","Завершить визит, оплатить,\nосвободить стол; записать состояние",50,395,340,78,fill=TEAL)
    n("choose","Подобрать стол",465,530,230,59)
    n("found","Стол найден?",480,625,200,93,"diamond",GOLD)
    n("reject","Зафиксировать отказ",785,640,300,64,fill=RED)
    n("open","Открыть посещение; добавить\nуход в приоритетную очередь",405,755,350,72,fill=TEAL)
    n("rec","Записать состояние;\nперейти к следующей заявке",410,865,340,66)
    n("drain","Обработать оставшиеся уходы",805,240,310,76,fill=TEAL)
    n("export","Экспорт CSV",850,365,220,58,"io");n("end","Конец",885,465,150,50,"start",TEAL)
    for a,b in [("start","init"),("init","more"),("more","due"),("more","drain"),("drain","export"),("export","end"),("due","depart"),("due","choose"),("choose","found"),("found","reject"),("found","open"),("open","rec")]:d.e(a,b)
    d.edges=[e for e in d.edges if (e[0],e[1]) not in [("more","due"),("more","drain"),("due","depart"),("due","choose"),("found","reject"),("found","open")]]
    d.e("more","due",label="Да",labelpos=(602,360));d.e("more","drain",label="Нет",labelpos=(745,272))
    d.e("due","depart",label="Да",labelpos=(440,425));d.e("depart","due",[(220,395),(220,360),(520,360),(520,406)])
    d.e("due","choose",label="Нет",labelpos=(620,510));d.e("found","reject",label="Нет",labelpos=(735,661))
    d.e("found","open",label="Да",labelpos=(601,741))
    d.e("reject","rec",[(1085,672),(1125,672),(1125,898),(750,898)])
    d.e("rec","more",[(410,898),(26,898),(26,283),(480,283)])
    d.save()
def components():
    d=Diagram("09_components","Компоненты программного прототипа",1380,740)
    n=d.node
    n("scenario","«artifact»\nВходные CSV\nrequests.csv · tables.csv",480,40,420,96,"class",BLUE,fs=18)
    n("python","«component» Python\nmain.py · simulator.py\nallocation.py",80,225,350,114,"class",TEAL,fs=18)
    n("java","«component» Java\nMain · Simulator\nStrategy · Tariff · Visit",950,225,350,114,"class",TEAL,fs=18)
    n("pout","«artifact»\nРезультаты Python (CSV)",80,415,350,88,"class",BLUE,fs=17)
    n("jout","«artifact»\nРезультаты Java (CSV)",950,415,350,88,"class",BLUE,fs=17)
    n("cmp","«component»\nСравнение CSV",535,415,310,88,"class",GOLD,fs=17)
    n("ana","«component»\nАналитика Matplotlib",80,575,350,88,"class",GOLD,fs=17)
    n("db","«database» PostgreSQL\nОтдельная физическая модель\nSQL-скрипты и представления",950,570,350,110,"class",BLUE,fs=17)
    d.e("scenario","python",[(550,136),(255,136),(255,225)],"вход",kind="dependency",labelpos=(340,127))
    d.e("scenario","java",[(830,136),(1125,136),(1125,225)],"вход",kind="dependency",labelpos=(1040,127))
    d.e("python","pout");d.e("java","jout");d.e("pout","cmp",kind="dependency");d.e("jout","cmp",kind="dependency");d.e("pout","ana")
    d.note("Симуляторы работают в памяти; подключение к СУБД отложено.",470,690,13)
    d.save()
def classes():
    d=Diagram("10_classes","UML · Классы Java",1670,1040)
    n=d.node
    n("strategy","«interface» SeatingStrategy\n+ select(tables, occupied, size): Table\n+ name(): String",625,56,427,112,"class",BLUE,fs=17)
    for i,x,label in [("first",75,"FirstFit"),("best",430,"BestFit"),("worst",785,"WorstFit")]:
        n(i,label+"\n+ select(...): Table\n+ name(): String",x,255,305,106,"class",TEAL,fs=17)
    n("sim","Simulator\n- strategy: SeatingStrategy\n+ run(scenario): Result",1190,55,390,115,"class",TEAL,fs=17)
    n("sc","Scenario\n+ tables: List<Table>\n+ requests: List<Request>\n+ load(path): Scenario",1190,255,390,135,"class",BLUE,fs=17)
    n("tab","Table (record)\n+ id: int\n+ capacity: int",1300,485,280,105,"class",BLUE,fs=17)
    n("req","Request (record)\n+ id, arrival, size, duration: int\n+ tariff: String",920,485,320,110,"class",BLUE,fs=17)
    n("visit","Visit\n- request: Request\n- table: Table\n- status: Status\n- end: Integer\n- amount: long\n+ finish(minute): void\n+ confirmPayment(success): long",515,465,355,225,"class",TEAL,fs=17)
    n("tariff","«abstract» Tariff\n+ price(minutes, size): long\n# perGuest(minutes): long\n+ of(name): Tariff",75,480,370,145,"class",BLUE,fs=17)
    n("std","StandardTariff\n# perGuest(minutes): long",50,760,340,100,"class",TEAL,fs=17)
    n("cap","CappedTariff\n# perGuest(minutes): long",450,760,340,100,"class",TEAL,fs=17)
    n("status","«enumeration» Status\nREJECTED\nACTIVE\nAWAITING_PAYMENT\nPAID",940,755,320,157,"class",GOLD,fs=17)
    for i,x in [("first",227.5),("best",582.5),("worst",937.5)]:d.e(i,"strategy",[(x,255),(x,210),(838.5,210),(838.5,168)],kind="realize")
    d.e("sim","strategy",kind="association",label="1")
    d.e("sim","sc",kind="dependency")
    d.e("sc","tab",[(1385,390),(1385,435),(1440,435),(1440,485)],"1 : *",kind="association",labelpos=(1420,425))
    d.e("sc","req",[(1190,322.5),(1080,322.5),(1080,485)],"1 : *",kind="association",labelpos=(1109,423))
    d.e("visit","req",label="1",kind="association");d.e("visit","tariff",label="расчёт",kind="dependency")
    d.e("visit","tab",[(870,570),(895,570),(895,660),(1440,660),(1440,590)],"0..1",kind="association",labelpos=(1260,650))
    d.e("visit","status",kind="association")
    d.e("std","tariff",[(220,760),(220,625)],kind="inherit")
    d.e("cap","tariff",[(620,760),(620,725),(360,725),(360,625)],kind="inherit")
    d.note("Сплошной треугольник без заливки — обобщение. Пунктирный треугольник — реализация интерфейса.",65,975,15)
    d.save()
def states():
    d=Diagram("11_states","Состояния заявки и посещения",1200,620)
    n=d.node
    d.frame("Заявка",40,36,1120,212)
    n("start","",95,128,25,25,"circle",INK,INK)
    n("pending","pending",190,105,180,70,"pill")
    n("accepted","accepted",520,85,190,70,"pill",TEAL)
    n("rejected","rejected",520,170,190,65,"pill",RED)
    n("end1","",1030,185,36,36,"final",WHITE)
    d.frame("Посещение",40,280,1120,300)
    n("a","active",125,375,190,76,"pill",TEAL)
    n("wait","awaiting_payment",430,375,255,76,"pill",GOLD)
    n("paid","paid",845,375,185,76,"pill",TEAL)
    n("end2","",1080,395,36,36,"final",WHITE)
    d.e("start","pending");d.e("pending","accepted",[(370,140),(435,140),(435,120),(520,120)],"стол найден",labelpos=(450,110))
    d.e("pending","rejected",[(370,140),(435,140),(435,202.5),(520,202.5)],"нет стола",labelpos=(468,192));d.e("rejected","end1")
    d.e("accepted","a",[(710,120),(775,120),(775,260),(220,260),(220,375)],"создать посещение",kind="dependency",labelpos=(420,267))
    d.e("a","wait",label="выход / расчёт",labelpos=(372,403))
    d.e("wait","paid",label="оплата успешна",labelpos=(764,403));d.e("paid","end2")
    d.e("wait","wait",[(557.5,451),(557.5,520),(725,520),(725,430),(685,430)],"ошибка оплаты",labelpos=(640,511))
    d.save()
if __name__=="__main__":
    asis();tobe();er();selection();billing();sim();components();classes();states();er(True)
