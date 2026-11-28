M=lambda n=60: ('tap','M',n)
S=lambda n=100: ('tap','M',n)       # dismiss a speech
Q=lambda n=70: ('tap','Q',n)
P=lambda n: ('hold','P',n)
O=lambda n: ('hold','O',n)
W=lambda n=50: ('wait',n)
R=[S()]                                   # intro speech
R+=[P(35),Q(),S(),S(),S(),S(),S(),('mark','frontdoor')]
R+=[P(70),W(),S(),('mark','back'),Q(),('mark','hall')]
R+=[P(67),Q(40),S(),S(),S(),W(),('mark','office'),P(60),M(),('mark','tokens')]
R+=[O(70),Q(),P(40),W(),S(),('mark','machines'),P(115),W(),S(),('mark','soap'),P(53),Q(),S(150),S(),S(),S(),('mark','washed')]
R+=[P(110),W(),S(),('mark','station'),P(80),M(),S(),S(),S(),S(),S(),('mark','ticket')]
R+=[O(50),Q(),S(250),S(),W(),S(),('mark','mill')]
R+=[P(36),Q(),W(70),O(90),M(),('mark','zen'),P(95),Q(),P(50),W(90),('mark','hills'),P(115),W(90),('mark','pond'),P(78),M(),S(),W(60),('mark','walter')]
R+=[P(35),W(),P(93),Q(),('mark','water'),P(20),W(),P(53),Q(),S(),S(),S(),S(),('mark','island')]
R+=[P(78),M(),O(43),Q(),('mark','castle')]
R+=[P(22),M(),('mark','spB'),P(80),W(),P(96),M(),('mark','spC'),O(28),Q(),('mark','cf'),O(70),W(),O(28),M(),('mark','spR')]
R+=[P(32),W(),P(112),W(),P(108),Q(),('mark','ck'),O(120),W(),O(52),M(),('mark','tongs'),O(60),W(),O(76),M(),('mark','spG')]
R+=[P(36),Q(),('mark','cm'),P(27),Q(),Q(),('mark','podual')]
R+=[P(60),W(),P(112),W(),P(78),M(),S(),W(80),('mark','hoot')]
R+=[O(82),W(),O(42),('mark','cn'),Q(),('mark','cj'),('hold','P',2),W(),('mark','ck2'),P(78),Q(),S(),('mark','mach')]
R+=[M(140)]*6+[('mark','won')]
R+=[S(200),O(82),W(),Q(),('mark','cn2'),P(44),W(),P(112),W(),('mark','cp'),P(53),Q(),S(),S(150),S(),S(),('mark','space')]
R+=[S(),P(55),W(90),('mark','crater'),P(112),W(90),S(),S(),S(),W(60),S(150),S(),('mark','zypod'),P(112),W(),P(32),M(),('mark','remote')]
R+=[O(40),W(),O(25),Q(),Q(),('mark','base'),P(102),W(),P(112),W(),P(64),M(),('mark','jacket')]
R+=[P(50),W(),P(93),Q(),('mark','loo'),P(10),W(),P(60),M(),('mark','para'),P(52),W(90),('mark','ctrl'),P(112),W(),P(68),Q(),S(),S(),S(),('mark','end'),S(),S(),('mark','end2')]
