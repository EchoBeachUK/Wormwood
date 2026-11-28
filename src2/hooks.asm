; =============================================================================
;  Story hooks: room entry events, special doors and talking characters
; =============================================================================

; ---- helpers -------------------------------------------------------------------
; sayw: make sure Wormwood is visible, then say HL
sayw:   push hl
        call wshow
        pop hl
        jp say

askw:   push hl
        call wshow
        pop hl
        jp ask

; take one token: NZ if paid, Z if none
pay_token:
        ld a,(coins)
        or a
        ret z
        dec a
        ld (coins),a
        call draw_status
        or 1
        ret

scream: ld b,6
.l:     push bc
        ld de,0x1418
        call beep
        ld de,0x1018
        call beep
        pop bc
        djnz .l
        ret

; ---- room entry events ------------------------------------------------------------
e_front:
        call firstvisit
        ret z
        ld hl,e_front1
        jp sayw

e_back:
        call firstvisit
        ret z
        ld hl,e_back1
        jp sayw

e_office:
        call firstvisit
        ret z
        ld hl,of1
        call sayw
        call scream
        ld hl,of2
        call say
        ld hl,of3
        call say
        ld a,F_OFFICE
        call set_flag
        call get_room
        ld l,(ix+RM_DESC)
        ld h,(ix+RM_DESC+1)
        jp force_msg

e_machines:
        call firstvisit
        ret z
        ld hl,e_mach1
        jp sayw

e_soap:
        call firstvisit
        ret z
        ld hl,e_soap1
        jp sayw

e_station:
        ld a,F_WASHED
        call test_flag
        jr nz,.clean
        ld hl,st1
        jp sayw
.clean: ld a,F_TICKET
        call test_flag
        ret nz
        call firstvisit
        ret z
        ld hl,st2
        jp sayw

e_mill:
        call firstvisit
        ret z
        ld hl,e_mill1
        jp sayw

e_spland:
        call firstvisit
        ret z
        ld hl,e_spl1
        jp sayw

e_spentr:
        ld a,F_ZYPOD
        call test_flag
        ret nz
        ld hl,zy1
        call sayw
        ld hl,zy2
        call say
        ld hl,zy3
        call say
        call get_npc
        call nz,npc_walk_off
        ld a,F_ZYPOD
        call set_flag
        call rumble
        ld hl,zy4
        jp sayw

e_fire:
        ld hl,0
        ld (heat),hl
        ret

; ---- talking characters (IY = npc) -----------------------------------------------
n_headcase:
        ld hl,hc1
        call sayw
        ld hl,hc2
        call ask
        jr nz,.yes
        ld hl,hc6
        jp force_msg
.yes:   ld hl,hc3
        call say
        call pay_token
        jr nz,.paid
        ld hl,hc7
        jp force_msg
.paid:  ld a,I_TICKET
        call add_item
        call draw_status
        ld hl,hc4
        call say
        call get_npc
        call nz,npc_walk_off
        ld a,F_TICKET
        call set_flag
        call whoosh
        call refresh_room
        ld hl,jingle_got
        call tune
        ld hl,hc5
        jp force_msg

n_boat: jp h_sea

; ---- special doors ------------------------------------------------------------------
h_frontdoor:
        ld a,F_WET
        call test_flag
        ld hl,fd10
        jp nz,show_msg
        ld hl,fd1
        call sayw
        ld hl,fd2
        call ask
        jr nz,.open
        ld hl,fd8
        call say
        call whide
        ld b,100
.pub:   halt
        djnz .pub
        call wshow
        ld hl,fd9
        jp force_msg
.open:  ld hl,fd3
        call say
        ld hl,fd4
        call say
        ld a,F_WET
        call set_flag
        ld hl,fd5
        call ask
        ld hl,fd6
        jp nz,force_msg
        ld hl,fd7
        jp force_msg

h_soap:
        ld a,F_WASHED
        call test_flag
        ld hl,sp5
        jp nz,show_msg
        call pay_token
        ld hl,sp6
        jp z,show_msg
        ld hl,jingle_got
        call tune
        ld hl,sp1
        call sayw
        ; outside, round the back, while Wormwood "washes"
        call whide
        ld a,1
        ld (nowurm),a
        ld a,R_BACK
        ld (room),a
        ld a,16
        ld (px),a
        xor a
        ld (pdir),a
        ld hl,0
        ld (lastmsg),hl
        call draw_room
        ld b,50
.p1:    halt
        djnz .p1
        call rumble
        ld hl,sp2
        call say
        call rumble
        ld hl,sp3
        call say
        xor a
        ld (nowurm),a
        ld a,F_WASHED
        call set_flag
        ld hl,jingle_win
        call tune
        ld hl,sp4
        jp sayw

h_train:
        ld a,F_TICKET
        call test_flag
        ld hl,tr1
        jp z,show_msg
        ld a,I_TICKET
        call remove_item
        call draw_status
        ld hl,tr2
        call sayw
        call whide
        ld a,P_TUNNEL
        call show_pic_panel
        ld hl,s_train
        call panel_title
        ld hl,tr3
        call force_msg
        ld b,12
.ch:    push bc
        ld de,0x5010
        call beep
        ld b,8
.hw:    halt
        djnz .hw
        pop bc
        djnz .ch
        ld hl,tr3
        call say
        call whoosh
        ld a,R_MILL
        ld b,40
        jp goto_room

h_falls:
        ld a,I_WATER
        call has_item
        ld hl,fa3
        jp nz,show_msg
        ld a,I_BOTTLE
        call has_item
        jr nz,.fill
        ld hl,fa2
        jp show_msg
.fill:  ld (hl),I_WATER
        call draw_status
        ld hl,fa1
        call force_msg
        ld hl,jingle_got
        jp tune

h_sea:
        ld a,F_BOAT
        call test_flag
        jr nz,.here
        ld hl,se1
        call sayw
        ld a,F_BOAT
        call set_flag
        call whoosh
        call whide
        call draw_room_walkon
        ld hl,se2
        call sayw
.here:  ld hl,se3
        call askw
        jr nz,.go
        ld hl,se6
        jp force_msg
.go:    call pay_token
        ld hl,se5
        jp z,force_msg
        ld hl,se4
        call say
        call whide
        ld a,R_ISLAND
        ld b,40
        jp goto_room

h_fire_l:
        ld hl,fl1
        jp show_msg

h_fire_m:
        ld a,F_GOTPOD
        call test_flag
        ld hl,fm5
        jp nz,show_msg
        ld a,F_FIREOUT
        call test_flag
        jr nz,.out
        ld a,I_WATER
        call has_item
        jr nz,.wet
        ld hl,fm1
        jp show_msg
.wet:   ld (hl),I_BOTTLE        ; empty bottle back
        ld a,F_FIREOUT
        call set_flag
        call draw_status
        ld b,30
.hiss:  push bc
        ld a,r
        and 7
        add a,2
        ld d,a
        ld e,20
        call beep
        pop bc
        djnz .hiss
        ld hl,fm2
        jp force_msg
.out:   ld a,I_TONGS
        call has_item
        jr nz,.grab
        ld hl,fm4
        jp show_msg
.grab:  ld (hl),I_PODUAL
        ld a,F_GOTPOD
        call set_flag
        call draw_status
        ld hl,fm3
        call force_msg
        ld hl,jingle_got
        jp tune

h_reactor:
        ld a,F_REACTOR
        call test_flag
        ld hl,re4
        jp nz,show_msg
        ld a,(spikes)
        cp 4
        ld hl,re1
        jp c,show_msg
        ld a,I_PODUAL
        call has_item
        ld hl,re2
        jp z,show_msg
        ld hl,re3
        call sayw
        call whide
        ld a,2
        jp machine

reactor_won:
        ld a,F_REACTOR
        call set_flag
        ld a,I_PODUAL
        call remove_item
        ld hl,jingle_win
        call tune
        ld a,R_CK
        ld (room),a
        call enter_room
        ld hl,msg_rwin
        call force_msg
        jp main_loop

h_walltime:
        ld a,F_REACTOR
        call test_flag
        ld hl,wt1
        jp z,show_msg
        ld hl,wt2
        call sayw
        ; time flashes past
        ld b,60
.fl:    push bc
        ld a,b
        and 7
        out (254),a
        ld hl,ATTR
        ld de,ATTR+1
        add a,a
        add a,a
        add a,a
        or 0x47
        ld (hl),a
        ld bc,17*32-1
        ldir
        ld de,0x0C06
        call beep
        halt
        pop bc
        djnz .fl
        xor a
        out (254),a
        call whide
        ld a,P_SP4
        call show_pic_panel
        ld hl,s_ship
        call panel_title
        ld hl,wt3
        call say
        call whoosh
        call whoosh
        ld hl,wt4
        call say
        ld a,R_SPLAND
        ld b,120
        jp goto_room

h_entrance:
        ld a,F_DOOR
        call test_flag
        jr z,.shut
        ld a,R_BENTR
        ld b,24
        jp goto_room
.shut:  ld a,I_REMOTE
        call has_item
        ld hl,en1
        jp z,show_msg
        ld a,F_DOOR
        call set_flag
        call refresh_room
        ld hl,en2
        call force_msg
        ld hl,jingle_got
        jp tune

h_safety:
        ld hl,sa1
        jp show_msg

h_hole_r:
        ld hl,ho1
        call sayw
        call whide
        call whoosh
        ld a,R_SPENTR
        ld b,104
        jp goto_room

h_hole_b:
        call whoosh
        ld a,200
        ld (px),a
        ld hl,ho2
        jp force_msg

h_hole_g:
        call whoosh
        ld a,120
        ld (px),a
        ld hl,ho3
        jp force_msg

h_jump:
        ld a,I_PARACHUTE
        call has_item
        ld hl,ju1
        jp z,show_msg
        ld hl,ju2
        call sayw
        call whide
        call whoosh
        ld hl,ju3
        call say
        ld hl,ju4
        call say
        jp game_won

; the island: if the RADIO TIMES has gone missing before Hoot got it, it's back on the rocks
e_island:
        ld a,F_HOOT
        call test_flag
        ret nz
        ld a,I_NEWSPAPER
        call has_item
        ret nz
        ld hl,taken+R_ISLAND
        ld a,(hl)
        or a
        ret z
        ld (hl),0
        jp draw_item
