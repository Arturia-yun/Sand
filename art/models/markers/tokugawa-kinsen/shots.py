"""Ortho camera poses shared by the rendering and plate scripts."""
DECK = .076

# yaw, elevation, frame width and height, world centre, longest edge in metres
SHOTS={
    'hero':(12,12,1600,2440,(.773,0,2.354),5.37),
    'base':(13,29,2020,1300,(0,0,.111),1.72),
    'badge':(-7,6,1440,945,(0,-.713,.04),.17),
    'socket':(26,22,1500,1080,(0,0,.17),.377),
    'fan':(11,4,1990,2140,(1.116,0,3.35),3.053),
    'front':(0,0,1620,2500,(.793,0,2.3955),5.36),
    'hinge':(22,7,1750,1480,(.261,0,2.619),.824),
    'silk':(-36,26,2060,1350,(1.279,0,3.68),1.69),
    'reverse':(156,6,1720,2040,(1.116,0,3.36),3.13),
    'high':(35,48,1710,2020,(.71,0,2.53),4.45),
    'angle':(48,-12,1580,2040,(1.07,0,3.43),2.83),
    'fastening':(-27,10,1650,1380,(.100,0,3.394),.479),
    'gilding':(18,18,2250,1410,(1.297,0,3.71),1.67),
    'joint':(-49,17,1690,1340,(.149,0,2.50),.43),
    'tip':(-12,9,1490,1330,(.27,0,4.513),.76),
}

for shot in ('fan','hinge','silk','reverse','angle','fastening','gilding','joint','tip'):
    yaw,alt,w,h,(x,y,z),size=SHOTS[shot]
    SHOTS[shot]=(yaw,alt,w,h,(x,y,z+DECK),size)
