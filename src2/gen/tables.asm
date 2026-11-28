; generated room/npc/item tables

NROOMS equ 43
R_FRONT equ 0
R_BACK equ 1
R_HALL equ 2
R_OFFICE equ 3
R_MACHINES equ 4
R_SOAP equ 5
R_STATION equ 6
R_TUNNEL equ 7
R_MILL equ 8
R_MILLIN equ 9
R_HILLS equ 10
R_POND equ 11
R_FALLS equ 12
R_BEACH equ 13
R_ISLAND equ 14
R_CA equ 15
R_CB equ 16
R_CC equ 17
R_CD equ 18
R_CE equ 19
R_CF equ 20
R_CG equ 21
R_CH equ 22
R_CI equ 23
R_CJ equ 24
R_CK equ 25
R_CL equ 26
R_CM equ 27
R_CN equ 28
R_CO equ 29
R_CP equ 30
R_SPLAND equ 31
R_SPCRATER equ 32
R_SPENTR equ 33
R_SPPOST equ 34
R_BENTR equ 35
R_BHOLES equ 36
R_BCLOAK equ 37
R_BFIRE equ 38
R_BLOO equ 39
R_BLOCKERS equ 40
R_BCTRL equ 41
R_BHATCH equ 42
F_WET equ 1
F_OFFICE equ 2
F_WASHED equ 3
F_TICKET equ 4
F_WALTER equ 5
F_BOAT equ 6
F_FIREOUT equ 7
F_GOTPOD equ 8
F_HOOT equ 9
F_REACTOR equ 10
F_ZYPOD equ 11
F_DOOR equ 12
F_BARMEE equ 13
F_FLIPT equ 14
F_ALIEN equ 15
F_ALIEN2 equ 16
F_SUDS equ 17
F_NEVER equ 18
I_TOKENS equ 1
I_SPIKEB equ 2
I_SPIKEC equ 3
I_SPIKER equ 4
I_SPIKEG equ 5
I_TICKET equ 6
I_BOTTLE equ 7
I_WATER equ 8
I_NEWSPAPER equ 9
I_ZEN equ 10
I_TONGS equ 11
I_PODUAL equ 12
I_REMOTE equ 13
I_JACKET equ 14
I_PARACHUTE equ 15
P_FRONT equ 0
P_BACK equ 1
P_CA equ 2
P_CB equ 3
P_CC equ 4
P_CD equ 5
P_CE equ 6
P_CF equ 7
P_CG equ 8
P_CH equ 9
P_CI equ 10
P_CJ equ 11
P_CK equ 12
P_CL equ 13
P_CM equ 14
P_CN equ 15
P_CO equ 16
P_CP equ 17
P_HALL equ 18
P_OFFICE equ 19
P_MACHINES equ 20
P_SOAP equ 21
P_STATION equ 22
P_STATIONT equ 23
P_TUNNEL equ 24
P_MILL equ 25
P_MILLIN equ 26
P_HILLS equ 27
P_POND equ 28
P_FALLS equ 29
P_BEACH equ 30
P_BEACHB equ 31
P_ISLAND equ 32
P_SP4 equ 33
P_SP1 equ 34
P_SP2 equ 35
P_SP2O equ 36
P_SP3 equ 37
P_BENTR equ 38
P_BHOLES equ 39
P_BCLOAK equ 40
P_BFIRE equ 41
P_BLOO equ 42
P_BLOCKERS equ 43
P_BCTRL equ 44
P_BHATCH equ 45
P_BDBASE1 equ 46
P_BDBASE2 equ 47
P_BDSPACE1 equ 48
P_BDSPACE2 equ 49
P_TITLE equ 50
P_STORY equ 51
P_MAP0 equ 52
P_HOME equ 53
P_FLOOR equ 54
P_ENDSKY equ 55
P_CAB equ 56
pic_table:
    db 1
    dw pic_front
    db 3
    dw pic_back
    db 3
    dw pic_ca
    db 3
    dw pic_cb
    db 4
    dw pic_cc
    db 4
    dw pic_cd
    db 4
    dw pic_ce
    db 4
    dw pic_cf
    db 3
    dw pic_cg
    db 7
    dw pic_ch
    db 6
    dw pic_ci
    db 4
    dw pic_cj
    db 3
    dw pic_ck
    db 6
    dw pic_cl
    db 6
    dw pic_cm
    db 4
    dw pic_cn
    db 6
    dw pic_co
    db 4
    dw pic_cp
    db 0
    dw pic_hall
    db 0
    dw pic_office
    db 6
    dw pic_machines
    db 6
    dw pic_soap
    db 4
    dw pic_station
    db 4
    dw pic_stationT
    db 4
    dw pic_tunnel
    db 3
    dw pic_mill
    db 6
    dw pic_millin
    db 3
    dw pic_hills
    db 4
    dw pic_pond
    db 3
    dw pic_falls
    db 6
    dw pic_beach
    db 6
    dw pic_beachB
    db 4
    dw pic_island
    db 0
    dw pic_sp4
    db 1
    dw pic_sp1
    db 4
    dw pic_sp2
    db 6
    dw pic_sp2o
    db 7
    dw pic_sp3
    db 6
    dw pic_bentr
    db 0
    dw pic_bholes
    db 0
    dw pic_bcloak
    db 6
    dw pic_bfire
    db 0
    dw pic_bloo
    db 0
    dw pic_blockers
    db 6
    dw pic_bctrl
    db 0
    dw pic_bhatch
    db 6
    dw pic_bdbase1
    db 0
    dw pic_bdbase2
    db 4
    dw pic_bdspace1
    db 0
    dw pic_bdspace2
    db 1
    dw pic_title
    db 3
    dw pic_story
    db 3
    dw pic_map0
    db 1
    dw pic_home
    db 6
    dw pic_floor
    db 6
    dw pic_endsky
    db 0
    dw pic_cab
bd_fam:         ; per picture: 0 or its shared backdrop (1..)
    db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,2,2,2,2,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0
bd_pics:        ; per backdrop: the pictures of its top and middle thirds
    db P_BDBASE1,P_BDBASE2
    db P_BDSPACE1,P_BDSPACE2
anim_table:     ; per anim set: bank, addr of the changes
    db 6
    dw anf
    db 6
    dw anb
room_table:
    dw room0
    dw room1
    dw room2
    dw room3
    dw room4
    dw room5
    dw room6
    dw room7
    dw room8
    dw room9
    dw room10
    dw room11
    dw room12
    dw room13
    dw room14
    dw room15
    dw room16
    dw room17
    dw room18
    dw room19
    dw room20
    dw room21
    dw room22
    dw room23
    dw room24
    dw room25
    dw room26
    dw room27
    dw room28
    dw room29
    dw room30
    dw room31
    dw room32
    dw room33
    dw room34
    dw room35
    dw room36
    dw room37
    dw room38
    dw room39
    dw room40
    dw room41
    dw room42
room0:
    db 0,255,0
    db 255,1,0,0
    db 255,0,0,0,1
    dw rname0, rdesc0, msg_cantgo, msg_cantgo, e_front
    dw rzen0
    db 96,160,192,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room1:
    db 1,255,0
    db 0,6,0,0
    db 255,0,0,0,2
    dw rname1, rdesc1, msg_cantgo, msg_cantgo, e_back
    dw rzen1
    db 0,56,2,16,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room2:
    db 18,255,0
    db 255,4,0,0
    db 9,0,0,0,0
    dw rname2, rdesc2, msg_cantgo, msg_cantgo, 0
    dw rzen2
    db 0,44,1,16,0
    dw msg_none
    db 0
    db 144,196,3,40,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room3:
    db 19,255,0
    db 255,255,0,0
    db 255,1,168,0,0
    dw rname3, rdesc3, msg_cantgo, msg_cantgo, e_office
    dw rzen3
    db 0,40,2,156,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room4:
    db 20,255,0
    db 2,5,0,0
    db 255,0,0,0,0
    dw rname4, rdesc4, msg_cantgo, msg_cantgo, e_machines
    dw rzen4
    db 196,252,128,120,0
    dw msg_none
    db 0
    db 100,148,130,0,0
    dw msg_none
    db 0
    db 148,196,131,0,0
    dw msg_none
    db 0
    dw 0
room5:
    db 21,255,0
    db 4,255,0,0
    db 255,0,0,0,0
    dw rname5, rdesc5, msg_cantgo, msg_cantgo, e_soap
    dw rzen5
    db 92,176,193,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room6:
    db 22,23,4
    db 1,7,0,0
    db 0,0,0,0,0
    dw rname6, rdesc6, msg_cantgo, msg_cantgo, e_station
    dw rzen6
    db 0,128,194,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room7:
    db 24,255,0
    db 6,255,0,18
    db 255,0,0,0,0
    dw rname7, rdesc7, msg_tunnelno, msg_tunnelno, 0
    dw rzen7
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room8:
    db 25,255,0
    db 255,10,18,0
    db 255,0,0,0,0
    dw rname8, rdesc8, msg_cantgo, msg_milll, e_mill
    dw rzen8
    db 112,152,9,200,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room9:
    db 26,255,0
    db 255,255,0,0
    db 1,10,24,0,0
    dw rname9, rdesc9, msg_cantgo, msg_cantgo, 0
    dw rzen9
    db 220,252,8,128,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room10:
    db 27,255,0
    db 8,11,0,0
    db 2,0,0,0,0
    dw rname10, rdesc10, msg_cantgo, msg_cantgo, 0
    dw rzen10
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room11:
    db 28,255,0
    db 10,12,0,0
    db 3,0,0,0,0
    dw rname11, rdesc11, msg_cantgo, msg_cantgo, 0
    dw rzen11
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room12:
    db 29,255,0
    db 11,13,0,0
    db 255,1,56,0,0
    dw rname12, rdesc12, msg_cantgo, msg_cantgo, 0
    dw rzen12
    db 184,236,195,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room13:
    db 30,31,6
    db 12,255,0,0
    db 4,0,0,0,0
    dw rname13, rdesc13, msg_cantgo, msg_cantgo, 0
    dw rzen13
    db 96,232,196,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room14:
    db 32,255,0
    db 13,255,0,0
    db 255,9,200,0,0
    dw rname14, rdesc14, msg_cantgo, msg_cantgo, e_island
    dw rzen14
    db 100,156,15,144,0
    dw msg_none
    db 67
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room15:
    db 2,255,0
    db 255,255,0,0
    db 255,2,72,0,0
    dw rname15, rdesc15, msg_cantgo, msg_cantgo, 0
    dw rzen15
    db 142,174,14,116,0
    dw msg_none
    db 56
    db 226,255,16,44,0
    dw msg_none
    db 19
    db 0,255,19,148,0
    dw msg_none
    db 195
    dw cand15
room16:
    db 3,255,0
    db 255,255,0,0
    db 255,3,200,0,0
    dw rname16, rdesc16, msg_cantgo, msg_cantgo, 0
    dw rzen16
    db 40,72,15,224,0
    dw msg_none
    db 35
    db 226,255,17,44,0
    dw msg_none
    db 19
    db 0,255,20,144,0
    dw msg_none
    db 195
    dw cand16
room17:
    db 4,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname17, rdesc17, msg_cantgo, msg_cantgo, 0
    dw rzen17
    db 40,72,16,224,0
    dw msg_none
    db 35
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand17
room18:
    db 5,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname18, rdesc18, msg_cantgo, msg_cantgo, 0
    dw rzen18
    db 0,255,22,140,0
    dw msg_none
    db 195
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand18
room19:
    db 6,255,0
    db 255,255,0,0
    db 255,4,168,0,0
    dw rname19, rdesc19, msg_cantgo, msg_cantgo, 0
    dw rzen19
    db 144,176,15,148,0
    dw msg_none
    db 57
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand19
room20:
    db 7,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname20, rdesc20, msg_cantgo, msg_cantgo, 0
    dw rzen20
    db 140,172,16,144,0
    dw msg_none
    db 57
    db 226,255,21,44,0
    dw msg_none
    db 19
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand20
room21:
    db 8,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname21, rdesc21, msg_cantgo, msg_cantgo, 0
    dw rzen21
    db 40,72,20,224,0
    dw msg_none
    db 35
    db 0,255,25,100,0
    dw msg_none
    db 195
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand21
room22:
    db 9,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname22, rdesc22, msg_cantgo, msg_cantgo, 0
    dw rzen22
    db 136,168,18,140,0
    dw msg_none
    db 57
    db 0,255,26,196,0
    dw msg_none
    db 195
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand22
room23:
    db 10,255,0
    db 255,255,0,0
    db 255,5,72,0,0
    dw rname23, rdesc23, msg_cantgo, msg_cantgo, 0
    dw rzen23
    db 226,255,24,44,0
    dw msg_none
    db 19
    db 0,255,27,196,0
    dw msg_none
    db 195
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand23
room24:
    db 11,255,0
    db 255,255,0,0
    db 255,11,120,0,0
    dw rname24, rdesc24, msg_cantgo, msg_cantgo, 0
    dw rzen24
    db 40,72,23,224,0
    dw msg_none
    db 35
    db 0,255,28,140,0
    dw msg_none
    db 195
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand24
room25:
    db 12,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname25, rdesc25, msg_cantgo, msg_cantgo, 0
    dw rzen25
    db 156,212,199,0,0
    dw msg_none
    db 0
    db 96,128,21,100,0
    dw msg_none
    db 57
    db 0,255,29,168,0
    dw msg_none
    db 195
    dw cand25
room26:
    db 13,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname26, rdesc26, msg_cantgo, msg_cantgo, 0
    dw rzen26
    db 96,156,197,0,0
    dw msg_none
    db 0
    db 196,224,22,196,0
    dw msg_none
    db 57
    db 0,255,30,196,9
    dw msg_hootno2
    db 195
    dw cand26
room27:
    db 14,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname27, rdesc27, msg_cantgo, msg_cantgo, 0
    dw rzen27
    db 108,180,198,0,0
    dw msg_none
    db 0
    db 196,224,23,196,0
    dw msg_none
    db 57
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand27
room28:
    db 15,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname28, rdesc28, msg_cantgo, msg_cantgo, 0
    dw rzen28
    db 140,164,24,140,0
    dw msg_none
    db 57
    db 226,255,29,36,0
    dw msg_none
    db 17
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw cand28
room29:
    db 16,255,0
    db 255,255,0,0
    db 5,0,0,0,0
    dw rname29, rdesc29, msg_cantgo, msg_cantgo, 0
    dw rzen29
    db 168,196,25,168,0
    dw msg_none
    db 57
    db 36,64,28,224,0
    dw msg_none
    db 35
    db 226,255,30,44,9
    dw msg_hootno
    db 19
    dw cand29
room30:
    db 17,255,0
    db 255,255,0,0
    db 255,0,0,0,0
    dw rname30, rdesc30, msg_cantgo, msg_cantgo, 0
    dw rzen30
    db 100,156,200,0,0
    dw msg_none
    db 0
    db 196,224,26,196,0
    dw msg_none
    db 57
    db 40,72,29,224,0
    dw msg_none
    db 35
    dw cand30
room31:
    db 33,255,0
    db 255,32,18,0
    db 255,0,0,0,0
    dw rname31, rdesc31, msg_cantgo, msg_shipno, e_spland
    dw rzen31
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room32:
    db 34,255,0
    db 31,33,0,0
    db 6,0,0,0,0
    dw rname32, rdesc32, msg_cantgo, msg_cantgo, 0
    dw rzen32
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room33:
    db 35,36,12
    db 32,34,0,0
    db 7,0,0,0,0
    dw rname33, rdesc33, msg_cantgo, msg_cantgo, e_spentr
    dw rzen33
    db 152,216,201,0,0
    dw msg_none
    db 0
    db 28,96,202,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room34:
    db 37,255,0
    db 33,255,0,0
    db 255,13,72,0,0
    dw rname34, rdesc34, msg_cantgo, msg_cantgo, 0
    dw rzen34
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room35:
    db 38,255,0
    db 255,36,0,0
    db 255,0,0,0,0
    dw rname35, rdesc35, msg_cantgo, msg_cantgo, 0
    dw rzen35
    db 0,64,33,168,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room36:
    db 39,255,0
    db 35,37,0,0
    db 255,0,0,0,0
    dw rname36, rdesc36, msg_cantgo, msg_cantgo, 0
    dw rzen36
    db 24,84,203,0,0
    dw msg_none
    db 0
    db 104,164,204,0,0
    dw msg_none
    db 0
    db 184,244,205,0,0
    dw msg_none
    db 0
    dw 0
room37:
    db 40,255,0
    db 36,38,0,142
    db 255,14,136,0,0
    dw rname37, rdesc37, msg_fireno, msg_fireno, 0
    dw rzen37
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room38:
    db 41,255,0
    db 37,39,0,0
    db 255,0,0,0,0
    dw rname38, rdesc38, msg_cantgo, msg_cantgo, e_fire
    dw rzen38
    db 196,244,39,208,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room39:
    db 42,255,0
    db 38,40,0,0
    db 255,0,0,0,0
    dw rname39, rdesc39, msg_cantgo, msg_cantgo, 0
    dw rzen39
    db 196,244,38,208,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room40:
    db 43,255,0
    db 39,41,0,0
    db 255,15,128,0,0
    dw rname40, rdesc40, msg_cantgo, msg_cantgo, 0
    dw rzen40
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room41:
    db 44,255,0
    db 40,42,0,0
    db 8,0,0,0,0
    dw rname41, rdesc41, msg_cantgo, msg_cantgo, 0
    dw rzen41
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
room42:
    db 45,255,0
    db 41,255,0,0
    db 255,0,0,0,0
    dw rname42, rdesc42, msg_cantgo, msg_cantgo, 0
    dw rzen42
    db 132,236,206,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    db 255,0,0,0,0
    dw msg_none
    db 0
    dw 0
cand15: db 2
    dw 0x406A,0x4078
cand16: db 2
    dw 0x404D,0x4058
cand17: db 1
    dw 0x406A
cand18: db 2
    dw 0x4046,0x405A
cand19: db 2
    dw 0x404A,0x407C
cand20: db 2
    dw 0x404D,0x4056
cand21: db 1
    dw 0x406A
cand22: db 2
    dw 0x404A,0x4058
cand23: db 1
    dw 0x4094
cand24: db 1
    dw 0x406A
cand25: db 1
    dw 0x4049
cand26: db 2
    dw 0x4049,0x405C
cand27: db 2
    dw 0x4049,0x405C
cand28: db 1
    dw 0x4074
cand29: db 1
    dw 0x4032
cand30: db 2
    dw 0x404A,0x405D
fgtab:     ; castle rooms CA..CP: 2 x (col, row, w, h), col 255 = none
    db 6,9,2,3,26,9,2,3
    db 13,9,3,3,255,0,0,0
    db 11,9,2,3,22,10,3,2
    db 8,9,2,3,23,9,3,3
    db 13,9,3,3,255,0,0,0
    db 18,9,2,3,255,0,0,0
    db 14,10,3,2,27,9,2,3
    db 6,9,2,3,22,9,2,3
    db 15,9,3,3,255,0,0,0
    db 7,10,3,2,23,9,2,3
    db 6,9,2,3,255,0,0,0
    db 16,9,3,3,255,0,0,0
    db 12,9,2,3,255,0,0,0
    db 14,10,3,2,255,0,0,0
    db 5,3,14,6,22,10,3,2
    db 8,9,2,3,22,9,2,3
RM_CAND equ 48
RM_PIC equ 0
RM_ALT equ 1
RM_ALTFLAG equ 2
RM_LEFT equ 3
RM_RIGHT equ 4
RM_LREQ equ 5
RM_RREQ equ 6
RM_NPC equ 7
RM_ITEM equ 8
RM_ITEMX equ 9
RM_ITEMFLAG equ 10
RM_ANIM equ 11
RM_NAME equ 12
RM_DESC equ 14
RM_BLOCK equ 16
RM_LBLOCK equ 18
RM_ENTER equ 20
RM_ZEN equ 22
RM_DOORS equ 24
DOORSIZE equ 8
NDOORS equ 3
SUDS_X equ 112
sweet_tab: db 1,12,1,3,5,3,5,19,0,7,12,2,9,5,4,11,19,1,13,12,3,15,5,0,17,19,2,19,12,4,21,5,1,23,19,3,25,12,0,27,5,2,29,19,4,30,5,0,31,12,1,32,19,2,33,5,3,35,19,0,37,12,2,39,5,4,41,19,1,255
fl_rooms: db 196,239,255,145,255,3
hook_table:
    dw h_frontdoor
    dw h_soap
    dw h_train
    dw h_falls
    dw h_sea
    dw h_fire_l
    dw h_fire_m
    dw h_reactor
    dw h_walltime
    dw h_entrance
    dw h_safety
    dw h_hole_r
    dw h_hole_b
    dw h_hole_g
    dw h_jump
npc_table:
    db 176
    dw spr_headcase
    db 2,0,0,4,1
    dw msg_none,msg_none,msg_none
    db 3
    dw n_headcase
    db 168
    dw spr_barmee
    db 3,0,0,13,1
    dw msg_none,n1t,n1a
    db 0
    dw 0
    db 120
    dw spr_fliptlid
    db 1,0,0,14,1
    dw msg_none,n2t,n2a
    db 0
    dw 0
    db 176
    dw spr_walter
    db 1,0,7,5,1
    dw msg_none,n3t,n3a
    db 0
    dw 0
    db 56
    dw spr_headcase
    db 2,0,0,18,0
    dw msg_none,msg_none,msg_none
    db 6
    dw n_boat
    db 200
    dw spr_hoot
    db 3,9,0,9,1
    dw n5h,n5t,n5a
    db 0
    dw 0
    db 160
    dw spr_alien
    db 4,0,0,15,1
    dw msg_none,n6t,n6a
    db 0
    dw 0
    db 96
    dw spr_zypod
    db 5,0,0,11,1
    dw msg_none,msg_none,msg_none
    db 0
    dw 0
    db 88
    dw spr_alien
    db 6,0,0,16,1
    dw msg_none,n8t,n8a
    db 0
    dw 0
    db 112
    dw spr_suds
    db 1,0,0,17,0
    dw msg_none,msg_none,msg_none
    db 0
    dw n_suds
NPCSIZE equ 17
item_table:
    dw spr_item_tokens
    db 6
    dw msg_tokens
    dw spr_item_spike
    db 1
    dw msg_spike
    dw spr_item_spike
    db 5
    dw msg_spike
    dw spr_item_spike
    db 2
    dw msg_spike
    dw spr_item_spike
    db 4
    dw msg_spike
    dw spr_item_ticket
    db 7
    dw msg_got
    dw spr_item_bottle
    db 5
    dw msg_got
    dw spr_item_water
    db 1
    dw msg_got
    dw spr_item_newspaper
    db 7
    dw msg_newspaper
    dw spr_item_zen
    db 6
    dw msg_zen
    dw spr_item_tongs
    db 7
    dw msg_tongs
    dw spr_item_podual
    db 2
    dw msg_got
    dw spr_item_remote
    db 7
    dw msg_remote
    dw spr_item_jacket
    db 3
    dw msg_jacket
    dw spr_item_parachute
    db 6
    dw msg_parachute
ITEMSIZE equ 5
item_names:
    dw iname_tokens
    dw iname_spikeb
    dw iname_spikec
    dw iname_spiker
    dw iname_spikeg
    dw iname_ticket
    dw iname_bottle
    dw iname_water
    dw iname_newspaper
    dw iname_zen
    dw iname_tongs
    dw iname_podual
    dw iname_remote
    dw iname_jacket
    dw iname_parachute
quips:
    dw msg_quip0
    dw msg_quip1
    dw msg_quip2
    dw msg_quip3
    dw msg_quip4
    dw msg_quip5
    dw msg_quip6
    dw msg_quip7
    dw msg_quip8
    dw msg_quip9
    dw msg_quip10
    dw msg_quip11
    dw msg_quip12
    dw msg_quip13
    dw msg_quip14
    dw msg_quip15
