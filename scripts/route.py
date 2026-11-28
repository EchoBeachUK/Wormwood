R=[('hold','P',330),('tap','M',40),            # TV room coin
   ('hold','P',75),('hold','P',16),('tap','M',60),  # governor: teeth
   ('hold','O',350),('tap','M',90),               # give MAD teeth
   ('hold','O',25),('tap','Q',60),                # through the hole
   ('hold','O',50),('tap','Q',40),                # into the laundrette machine
   ]+[('tap','M',130)]*10+[  # spin for the frock
   ('tap','Q',40),
   ('hold','P',60)]
R+=[('hold','P',83),('tap','M',60),      # park coin
    ('hold','P',40),('hold','P',60)]
R+=[('tap','M',90),('mark','bobby'),('hold','O',10),('tap','Q',60),('mark','pm'),
    ('hold','O',30),('tap','M',90),('mark','tape'),('hold','P',40),('tap','Q',60),('mark','back7')]
R+=[('hold','O',162),('tap','Q',60),('hold','O',34),('tap','M',90),('mark','sid'),
    ('hold','P',40),('tap','Q',60),('mark','park2')]
R+=[('hold','P',220),('hold','P',66),('tap','M',60),('mark','kipper'),('hold','P',150)]
R+=[('hold','P',12),('tap','M',90),('mark','robot'),('hold','P',60),('mark','hall')]
R+=[('tap','M',60),('hold','P',90),('hold','P',220),('mark','drawing')]
R+=[('hold','P',16),('tap','M',60),('hold','P',220),('hold','P',60),('mark','studio')]
R+=[('hold','O',16),('tap','M',120),('mark','prof'),('hold','O',50),('mark','keyroom')]
R+=[('tap','M',60),('hold','P',150),('mark','reactor')]
R+=[('tap','Q',60),('mark','rmach')]+[('tap','M',140)]*5+[('mark','won'),('wait',100),('mark','won2')]
