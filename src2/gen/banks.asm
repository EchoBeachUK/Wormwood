; generated: banked data
        MMU 3, 7
        ORG 0xC000
npc_load:
        DISP 0xEC00
        include "gen/npcspr.asm"
npc_end:
pic_sp3: incbin "gen/pic_sp3.zx0"
hi_end:
        ENT
        ASSERT hi_end <= 0xFFF4
        ASSERT npc_end <= 0xFFF4
        ASSERT $ <= 0xDB00
        MMU 3, 1
        ORG 0xC000
        include "gen/worm.asm"
        ASSERT $ == 0xC000 + 6084
pic_home: incbin "gen/pic_home.zx0"
pic_title: incbin "gen/pic_title.zx0"
pic_front: incbin "gen/pic_front.zx0"
pic_sp1: incbin "gen/pic_sp1.zx0"
bank1_end:
        ASSERT $ <= 0xFFF4
        MMU 3, 3
        ORG 0xC000
pic_back: incbin "gen/pic_back.zx0"
pic_map0: incbin "gen/pic_map0.zx0"
pic_ca: incbin "gen/pic_ca.zx0"
pic_mill: incbin "gen/pic_mill.zx0"
pic_falls: incbin "gen/pic_falls.zx0"
pic_cb: incbin "gen/pic_cb.zx0"
pic_story: incbin "gen/pic_story.zx0"
pic_hills: incbin "gen/pic_hills.zx0"
pic_cg: incbin "gen/pic_cg.zx0"
pic_ck: incbin "gen/pic_ck.zx0"
bank3_end:
        ASSERT $ <= 0xFFF4
        MMU 3, 4
        ORG 0xC000
pic_pond: incbin "gen/pic_pond.zx0"
pic_tunnel: incbin "gen/pic_tunnel.zx0"
pic_cd: incbin "gen/pic_cd.zx0"
pic_ce: incbin "gen/pic_ce.zx0"
pic_stationT: incbin "gen/pic_stationT.zx0"
pic_cj: incbin "gen/pic_cj.zx0"
pic_island: incbin "gen/pic_island.zx0"
pic_sp2: incbin "gen/pic_sp2.zx0"
pic_station: incbin "gen/pic_station.zx0"
pic_cc: incbin "gen/pic_cc.zx0"
pic_cn: incbin "gen/pic_cn.zx0"
pic_cp: incbin "gen/pic_cp.zx0"
pic_cf: incbin "gen/pic_cf.zx0"
pic_bdspace1: incbin "gen/pic_bdspace1.zx0"
bank4_end:
        ASSERT $ <= 0xFFF4
        MMU 3, 6
        ORG 0xC000
pic_ci: incbin "gen/pic_ci.zx0"
pic_beachB: incbin "gen/pic_beachB.zx0"
anf: incbin "gen/anf.bin"
pic_cm: incbin "gen/pic_cm.zx0"
pic_bfire: incbin "gen/pic_bfire.zx0"
pic_machines: incbin "gen/pic_machines.zx0"
pic_sp2o: incbin "gen/pic_sp2o.zx0"
pic_cl: incbin "gen/pic_cl.zx0"
pic_endsky: incbin "gen/pic_endsky.zx0"
anb: incbin "gen/anb.bin"
pic_co: incbin "gen/pic_co.zx0"
pic_soap: incbin "gen/pic_soap.zx0"
pic_floor: incbin "gen/pic_floor.zx0"
pic_bentr: incbin "gen/pic_bentr.zx0"
pic_bctrl: incbin "gen/pic_bctrl.zx0"
pic_beach: incbin "gen/pic_beach.zx0"
pic_millin: incbin "gen/pic_millin.zx0"
pic_bdbase1: incbin "gen/pic_bdbase1.zx0"
bank6_end:
        ASSERT $ <= 0xFFF4
        MMU 3, 7
        ORG 0xDB00
pic_ch: incbin "gen/pic_ch.zx0"
        include "gen/bank7data.asm"
        include "music.asm"
        ASSERT $ <= 0xEC00, "bank 7 full (0xEC00+ is BASIC workspace)"
bank7_end:
        ASSERT $ <= 0xFFF4
        MMU 3, 0
