"""What is on screen when. kind: vid(name,offset,speed,cropY) | pho(name,x0,x1,zoom) | pol(name) | card names drawn in film.py"""
from timeline import AT,EN,DUR
A=lambda i,o=0:AT[i]+o
SHOTS=[(0,'vid','drone',0,.9,240),(A('a2',-.2),'vid','signv',0,1,175),(A('a3',-.2),'vid','field',0,1,300),(A('a3',2.3),'vid','pond',0,1,330),(A('a3',3.3),'vid','trees',.85,.7,250),(A('a3',4.2),'vid','fish',0,1,330),(A('a3',5.2),'pho','egg',.5,.5,1.12),(A('a3',6.0),'vid','smile',.6,1,250),
(A('a4',-.3),'menu'),(A('b1',-.35),'title',1),(EN['b1']+.35,'pol','sign1'),(A('b2',1.85),'vid','drone2',.5,1,260),(A('b2',3.6),'vid','veg',1.0,.8,280),(A('b2',4.45),'vid','lime',.2,1,240),(A('b2',5.7),'vid','hens',2.2,.9,215),(A('b3',-.2),'vid','eggplant',.1,1,300),(A('b3',1.7),'vid','banana',2.4,1,170),
(A('c1',-.35),'title',2),(EN['c1']+.35,'phone'),(A('c3',-.2),'net'),(A('d1',-.35),'title',3),(EN['d1']+.35,'pho','baskets',.05,.55,1.0),(A('d2',2.35),'pho','egg',.5,.5,1.05),(A('d2',3.7),'pho','baskets',.42,.42,1.5),(A('d3',-.2),'pol','basket_give'),
(A('e1',-.4),'sum'),(A('e1',2.7),'pol','sign2'),(A('e2',-.25),'end')]
FLASH=[A('b2',.75),A('b3',1.0),A('b3',2.6)]
POP=[A('a4',2.7),A('a4',3.2),A('a4',3.7),A('c2',2.35),A('c2',3.65)]+[A('c3',.3+.3*i) for i in range(5)]+[A('e1',.15),A('e1',.95),A('e1',1.6)]
