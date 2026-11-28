; =============================================================================
;  WORMWOOD  -  ZX Spectrum 128K
;  Program concept and graphics by Steve Broad 1987 / 2023
;  Written by Steve Broad for Mycat Software
;  Assemble: sjasmplus wormwood.asm   (after python3 build_assets2.py)
; =============================================================================

        DEVICE ZXSPECTRUM128

; ---- memory below the code (free once the BASIC loader has run) -------------
SAVEBUF   equ 0x5B00            ; 192 bytes bitmap + 24 attrs under Wormwood
LINETAB   equ 0x5C00            ; 192 x 2 bytes screen line addresses
VARS      equ 0x5D80            ; variables (128 bytes)
FLIPTAB   equ 0x5E00            ; 256 byte bit-reverse table
STACKTOP  equ 0x6000
npcstrip  equ 0xC000            ; in bank 7 (the shadow screen, free between scrolls)

ATTR      equ 0x5800
PLAYER_Y  equ 64                ; top line of Wormwood (rows 8..13)
NPC_Y     equ 72                ; NPCs 40 lines tall (rows 9..13)
ITEM_Y    equ 96                ; items 16 lines (rows 12..13)
NINV      equ 6

; variables ------------------------------------------------------------------
frames    equ VARS+0            ; 2  (ISR counter)
room      equ VARS+2
px        equ VARS+3
pdir      equ VARS+4            ; 0 right 1 left
anim      equ VARS+5
oldcol    equ VARS+6
inp       equ VARS+7
pinp      equ VARS+8
press     equ VARS+9
coins     equ VARS+10           ; tokens
spikes    equ VARS+11
heat      equ VARS+12           ; 2
ctrl      equ VARS+14           ; 1 keys 2 kempston 3 protek 4 sinclair
lastmsg   equ VARS+15           ; 2
quip      equ VARS+17
losses    equ VARS+18
rig       equ VARS+19
mtype     equ VARS+20
mstate    equ VARS+21
mnext     equ VARS+22
mtimer    equ VARS+23
spr_x     equ VARS+24
spr_y     equ VARS+25
spr_h     equ VARS+26
spr_w     equ VARS+27
spr_flip  equ VARS+28
cur_y     equ VARS+29
prt_col0  equ VARS+30
prt_row   equ VARS+31
prt_col   equ VARS+32
prt_attr  equ VARS+33
rndseed   equ VARS+34           ; 2
inv       equ VARS+36           ; 6 slots
ridx      equ VARS+42           ; 3 reels
rpix      equ VARS+45
rspin     equ VARS+48
rstop     equ VARS+51
lights    equ VARS+54
wvis      equ VARS+55           ; Wormwood currently drawn
rowm      equ VARS+56           ; 4  (rowg = rowm+4, same page)
rowg      equ VARS+60           ; 4
entered   equ VARS+64
animf     equ VARS+65
animt     equ VARS+66
zenflip   equ VARS+67
nowurm    equ VARS+68           ; 1 = don't draw Wormwood
kicked    equ VARS+69
gstep     equ VARS+70
armf      equ VARS+71
wfront    equ VARS+72           ; 1 = Wormwood faces us (talking)
musicon   equ VARS+73
cursong   equ VARS+74
walkin    equ VARS+75           ; 1 = the NPC walks on instead of being drawn
candt     equ VARS+76
npcx      equ VARS+77           ; NPC x while walking
stripok   equ VARS+78
wwas      equ VARS+79
curport   equ VARS+80           ; last value written to 0x7FFD
scrbit    equ VARS+81           ; 8 = show the shadow screen (bank 7)
prow      equ VARS+82           ; Wormwood's top character row (3..9 in the castle)
oldrow    equ VARS+83
scrolldir equ VARS+84           ; next room scrolls in: 0 no 1 from right 2 left 3 top 4 bottom
dtimer    equ VARS+85
hcq       equ VARS+86
sc_dir    equ VARS+87
sc_k      equ VARS+88
sc_src    equ VARS+89
sc_dst    equ VARS+90
fg_r0     equ VARS+91
fg_r1     equ VARS+92
fg_c0     equ VARS+93
fg_c1     equ VARS+94
fg_n      equ VARS+95
fg_lines  equ VARS+106
fg_ar     equ VARS+107
fg_dc     equ VARS+108
fg_src    equ VARS+109
fg_y      equ VARS+110
keytab    equ VARS+96           ; 5 x (port, mask): right left down up fire
health    equ VARS+111
htimer    equ VARS+112
fl_on     equ VARS+113          ; balloon: 0 none, 1 waiting to be drawn, 2 drawn
fl_x      equ VARS+114
fl_y      equ VARS+115
fl_t      equ VARS+116
fl_dx     equ VARS+117
fl_ink    equ VARS+118
fl_ox     equ VARS+119
fl_oy     equ VARS+120
fl_mode   equ VARS+121          ; 0 balloons, 1 Suds's bubbles
fl_cnt    equ VARS+122          ; bubbles popped
sw_on     equ VARS+123          ; a sweet is on the floor
sw_x      equ VARS+124
fl_dy     equ VARS+125          ; balloon: up/down drift
wyoff     equ VARS+126          ; ending: Wormwood drawn this many lines below prow
VARSEND   equ VARS+127

        ORG 0x6000

; =============================================================================
start:
        di
        ld sp,STACKTOP
        ld a,0x10               ; RAM 0 at 0xC000, 48K BASIC ROM
        ld bc,0x7FFD
        out (c),a
        ld a,0x39               ; IM2: ROM 0x3900-0x39FF is all FF -> vector 0xFFFF
        ld i,a
        im 2
        xor a
        out (254),a
        ld hl,VARS
        ld de,VARS+1
        ld bc,VARSEND-VARS-1
        ld (hl),0
        ldir
        call init_tables
        ld a,0x11               ; the interrupt jump must be in bank 1 (Wormwood) too
        call .im2j
        ld a,0x17               ; ... and in bank 7
        call .im2j
        jr .im2d
; A = port value: put the IM2 jump at 0xFFF4/0xFFFF in that bank (this code is low in memory)
.im2j:  ld bc,0x7FFD
        out (c),a
        ld hl,isr
        ld a,0xC3
        ld (0xFFF4),a
        ld (0xFFF5),hl
        ld a,0x18
        ld (0xFFFF),a
        ret
.im2d:
        ld hl,0xC000            ; NPC sprites: loaded into the shadow screen, kept at 0xEC00
        ld de,0xEC00
        ld bc,hi_end-0xEC00
        ldir
        ld a,0x10
        ld bc,0x7FFD
        out (c),a
        ld (curport),a
        ld a,8
        ld (prow),a
        ld a,1
        ld (ctrl),a
        ld (musicon),a
        ld hl,default_keys
        ld de,keytab
        ld bc,10
        ldir
        ei
        jp title

default_keys:
        db 0xDF,1, 0xDF,2, 0xFD,1, 0xFB,1, 0x7F,4      ; P O A Q M

; ---- interrupt service routine (reached via JR at 0xFFFF -> 0xFFF4) --------
        include "part_b.asm"

; ---- banked data access ------------------------------------------------------
; A = bank (0..7): page it in at 0xC000 (interrupts must be off unless bank 0)
setbank:
        push bc
        ld c,a
        ld a,(scrbit)
        or c
        or 0x10
        ld (curport),a
        ld bc,0x7FFD
        out (c),a
        pop bc
        ret

; A = picture id -> decompress to the screen
show_pic:
        ld de,0x4000
; A = picture, DE = where to unpack it
unpack_pic:
        push de
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        ld de,pic_table
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        di
        call setbank
        pop de
        call dzx0_standard
        xor a
        call setbank
        ei
        ret

; ---- music (player in bank 7) ---------------------------------------------------
; A = song: remember it and start it if music is on
play_song:
        ld (cursong),a
        ld c,a
        ld a,(musicon)
        or a
        ret z
        di
        ld a,7
        call setbank
        ld a,c
        call mus_init
        xor a
        call setbank
        ei
        ret

music_stop:
        di
        ld a,7
        call setbank
        call mus_silence
        xor a
        call setbank
        ei
        ret

toggle_music:
        ld a,(musicon)
        xor 1
        ld (musicon),a
        jr z,music_stop
        ld a,(cursong)
        jr play_song

; during play: key 6 turns the music on and off
music_key:
        ld a,0xEF
        in a,(254)
        cpl
        and 0x10
        ld hl,.down
        ld c,(hl)
        ld (hl),a
        ret z                   ; not pressed
        cp c
        ret z                   ; still held from last time
        call toggle_music
        ld hl,msg_mus0
        ld a,(musicon)
        or a
        jp z,show_msg
        ld hl,msg_mus1
        jp show_msg
.down:  db 0

; the room's item glows through the colours so you can see it's there to pick up
; (left alone while Wormwood stands over it, so he keeps his own colours)
item_tick:
        ld a,(frames)
        and 7
        ret nz
        call room_item
        ret z
        ld (.it),a
        call get_room
        ld a,(ix+RM_ITEMX)
        ld b,a
        ld a,(px)
        add a,24
        sub b                   ; px+24-itemx: overlap if 0 < this < 40
        jr c,.go
        jr z,.go
        cp 40
        jr nc,.go
        cp 8                    ; really over it: say what it is
        ret c
        cp 32
        ret nc
        ld a,(.it)
        dec a
        add a,a
        ld l,a
        ld h,0
        ld de,item_names
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp show_msg
.it:    db 0
.go:    ld a,(.n)
        inc a
        cp 6
        jr c,$+3
        xor a
        ld (.n),a
        ld e,a
        ld d,0
        ld hl,.cols
        add hl,de
        ld a,b
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld a,(hl)
        ld b,12
        ld de,0x0202
        jp ink_block
.n:     db 0
.cols:  db 2,6,4,5,3,7

; the waterfall: its streaks slide down 2 lines every other frame (lines 16-63,
; above Wormwood's head; only the water's own pixels move)
falls_tick:
        ld a,(room)
        cp R_FALLS
        ret nz
        ld a,(frames)
        and 1
        ret nz
        ld hl,.masks
        ld c,24
.col:   ld b,(hl)
        inc hl
        push hl
        ld a,62
        call .ad
        ld a,(hl)
        ld (.t0),a
        ld a,63
        call .ad
        ld a,(hl)
        ld (.t1),a
        ld a,63
.y:     ld (.cy),a
        call .ad
        ex de,hl
        ld a,(.cy)
        sub 2
        call .ad
        ld a,(hl)
        ex de,hl
        xor (hl)
        and b
        xor (hl)
        ld (hl),a
        ld a,(.cy)
        dec a
        cp 17
        jr nz,.y
        ld a,16
        call .ad
        ld a,(.t0)
        xor (hl)
        and b
        xor (hl)
        ld (hl),a
        ld a,17
        call .ad
        ld a,(.t1)
        xor (hl)
        and b
        xor (hl)
        ld (hl),a
        pop hl
        inc c
        ld a,c
        cp 28
        jr nz,.col
        ret
; A = line (0..127) -> HL = its screen address + column C
.ad:    add a,a
        ld l,a
        ld h,LINETAB/256
        ld a,(hl)
        inc l
        ld h,(hl)
        add a,c
        ld l,a
        ret
.masks: db 0x0F,0xFF,0xFF,0xFE
.t0:    db 0
.t1:    db 0
.cy:    db 0

; pick the tune for the part of the world we're in
area_song:
        ld a,(room)
        ld c,1
        cp R_CA
        jr c,.s
        inc c
        cp R_SPLAND
        jr c,.s
        inc c
.s:     ld a,(cursong)
        cp c
        ret z
        ld a,c
        jp play_song

; laundrette animation: copy the next top-third frame
do_anim:
        call get_room
        ld a,(ix+RM_ANIM)
        or a
        ret z
        ld hl,animt
        inc (hl)
        ld a,(hl)
        cp 8
        ret c
        ld (hl),0
        ld a,(animf)
        inc a
        cp 3
        jr c,$+3
        xor a
        ld (animf),a
        ld c,a                  ; frame 0..2
        ld a,(ix+RM_ANIM)
        dec a                   ; set 0/1 -> 3 bytes each
        ld l,a
        add a,a
        add a,l
        ld l,a
        ld h,0
        ld de,anim_table
        add hl,de
        ld a,(hl)               ; bank
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        di
        call setbank
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = number of changing bytes
        inc hl
        ld b,0
.e:     push de
        ld e,(hl)
        inc hl
        ld d,(hl)               ; screen address
        inc hl
        push hl
        add hl,bc
        ld a,(hl)
        ld (de),a
        pop hl
        inc hl
        inc hl
        inc hl
        pop de
        dec de
        ld a,d
        or e
        jr nz,.e
        xor a
        call setbank
        ei
        ret

; =============================================================================
;  Text
; =============================================================================
        include "part_c.asm"

; ---- 64 column text --------------------------------------------------------------
; print string HL at row B col C (0..63) with attribute A ; 13 = newline, 0 = end
print64_at:
        ld (prt_attr),a
        ld a,b
        ld (prt_row),a
        ld a,c
        ld (prt_col),a
        ld (prt_col0),a
        call txt_start
.next:  call txt_get
        or a
        ret z
        cp 13
        jr nz,.ch
        ld a,(prt_col0)
        ld (prt_col),a
        ld a,(prt_row)
        inc a
        ld (prt_row),a
        jr .next
.ch:    push hl
        call print64_char
        pop hl
        jr .next

print64_char:
        sub 32
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,font64
        add hl,de
        push hl
        ld a,(prt_row)
        add a,a
        add a,a
        add a,a
        call yaddr
        ld a,(prt_col)
        srl a
        add a,l
        ld l,a
        pop de
        ld a,(prt_col)
        and 1
        ld b,8
        jr nz,.odd
.ev:    ld a,(hl)
        and 0x0F
        ld c,a
        ld a,(de)
        or c
        ld (hl),a
        inc h
        inc de
        djnz .ev
        jr .attr
.odd:   ld a,(de)
        rrca
        rrca
        rrca
        rrca
        ld c,a
        ld a,(hl)
        and 0xF0
        or c
        ld (hl),a
        inc h
        inc de
        djnz .odd
.attr:  ld a,(prt_row)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(prt_col)
        srl a
        add a,l
        ld l,a
        ld a,h
        adc a,ATTR/256
        ld h,a
        ld a,(prt_attr)
        ld (hl),a
        ld hl,prt_col
        inc (hl)
        ret

; print HL centred (64 col) on row B with attr A
print64_centre:
        push af
        push hl
        ld c,0
.len:   ld a,(hl)
        or a
        jr z,.got
        inc c
        inc hl
        jr .len
.got:   ld a,64
        sub c
        srl a
        ld c,a
        pop hl
        pop af
        jp print64_at

; show message HL in the message area (rows 18..21) unless already showing
show_msg:
        ld de,(lastmsg)
        or a
        sbc hl,de
        add hl,de
        ret z
force_msg:
        ld (lastmsg),hl
        push hl
        ld b,18
        ld c,4
        ld a,0x47
        call clear_rows
        pop hl
        ld a,(hl)
        or a
        ret z
        ld b,18
        ld c,0
        ld a,0x47
        call print64_at
        jp blip

; print 2-digit number A (64 col)
print64_num2:
        ld b,'0'-1
.t:     inc b
        sub 10
        jr nc,.t
        add a,10+'0'
        push af
        ld a,b
        call print64_char
        pop af
        jp print64_char

; ---- dialogue helpers ----------------------------------------------------------
; say: show message HL, wait for a key (or about 6 seconds)
say:
        call face_front
        call force_msg
        call wait_or_key
        jp face_side
wait_or_key:
        call wait_release
        ld b,0
.w:     halt
        halt
        push bc
        call anykey
        pop bc
        jr nz,.k
        djnz .w
        ret
.k:     jp wait_release

; ask: show question HL, wait for FIRE/Y (yes -> NZ) or DOWN/N (no -> Z)
ask:
        call face_front
        call force_msg
        call ask_i
        push af
        call face_side
        pop af
        ret
ask_i:  call wait_release
.w:     halt
        call read_input
        bit 4,a
        jr nz,.yes
        bit 2,a
        jr nz,.no
        ld a,0xDF               ; Y
        in a,(254)
        bit 4,a
        jr z,.yes
        ld a,0x7F               ; N
        in a,(254)
        bit 3,a
        jr z,.no
        jr .w
.yes:   call blip
        call wait_release
        or 1
        ret
.no:    call blip
        call wait_release
        xor a
        ret

; Wormwood turns to face us while he talks, and back again afterwards
face_front:
        push hl
        ld a,1
        jr face_set
face_side:
        push hl
        xor a
face_set:
        ld hl,wfront
        cp (hl)
        jr z,.same
        ld (hl),a
        ld a,(wvis)
        or a
        jr z,.same
        call whide
        call wshow
.same:  pop hl
        ret

; =============================================================================
;  Sound (beeper)
; =============================================================================
        include "part_d.asm"

whoosh: ld e,4
        ld d,10
.l:     push de
        ld e,3
        call beep
        pop de
        inc d
        inc d
        ld a,d
        cp 120
        jr c,.l
        ret

rumble: ld b,40
.l:     push bc
        ld a,r
        and 0x3F
        add a,40
        ld d,a
        ld e,3
        call beep
        pop bc
        djnz .l
        ret

; =============================================================================
;  Input
; =============================================================================
        include "part_e.asm"

; =============================================================================
;  Title: the gates open to reveal the controls, Wormwood, the map
; =============================================================================
title:
        ld sp,STACKTOP
        call black_attrs
        ld a,P_TITLE
        call show_pic
        xor a
        call play_song
        call wait_key
        ; ---- capture the closed gates (buffer is in bank 7) ----
        di
        ld a,7
        call setbank
        ld hl,gate_closed
        ld (.dst+1),hl
        ld b,5*8
.cap:   push bc
        ld a,b
        call yaddr
        ld a,l
        add a,10
        ld l,a
.dst:   ld de,0
        ld bc,12
        ldir
        ld (.dst+1),de
        pop bc
        inc b
        ld a,b
        cp 16*8
        jr nz,.cap
        ld hl,ATTR+5*32+10
        ld b,11
.capa:  push bc
        ld bc,12
        ldir
        ld bc,20
        add hl,bc
        pop bc
        djnz .capa
        xor a
        call setbank
        ei
        ; ---- slide them open ----
        ld a,1
        ld (gstep),a
.open:  call draw_gate
        ld de,0xA008
        call beep
        ld b,4
.hw:    halt
        djnz .hw
        ld a,(gstep)
        inc a
        ld (gstep),a
        cp 7
        jr nz,.open
        ld hl,jingle_got
        call tune
        call show_mstate
        ; ---- selection ----
.sel:   halt
        ld a,(frames)
        and 7
        jr nz,.nocyc
        ld hl,ATTR+6*32+10
        ld b,6
.cy:    push bc
        push hl
        ld a,(hl)
        inc a
        and 7
        jr nz,$+4
        ld a,2
        or 0x40
        ld b,12
.cy2:   ld (hl),a
        inc hl
        djnz .cy2
        pop hl
        ld bc,32
        add hl,bc
        pop bc
        djnz .cy
.nocyc: ld a,0xF7
        in a,(254)
        cpl
        and 0x1F
        jr nz,.k15
        ld a,0xEF               ; 6: music on/off
        in a,(254)
        bit 4,a
        jr nz,.sel
        call blip
        call toggle_music
        call show_mstate
        call wait_release
        jr .sel
.k15:   ld c,1
        rra
        jr c,.chosen
        inc c
        rra
        jr c,.chosen
        inc c
        rra
        jr c,.chosen
        inc c
        rra
        jr c,.chosen
        call redefine
        jp .sel
.chosen:
        ld a,c
        ld (ctrl),a
        call blip
        call wait_release
        ; ---- this is Wormwood: arms swinging like a pendulum ----
        call black_attrs
        ld a,P_STORY
        call show_pic
        ld hl,s_story1
        ld b,1
        ld a,0x38+2+64
        call print_centre
        ld hl,s_story2
        ld bc,0x0304
        ld a,0x38
        call print64_at
        call balloon_game
        ; ---- screen 0: the whole map ----
        ld a,P_MAP0
        call show_pic_panel
        ld hl,s_map1
        call panel_title
        ld hl,s_map2
        call force_msg
        call wait_key
        ld hl,s_keys
        call force_msg
        call wait_key
        jp new_game

; draw the gate halves for step gstep (1..6); the gate data lives in bank 7
draw_gate:
        di
        ld a,7
        call setbank
        call draw_gate_i
        xor a
        call setbank
        ei
        ret
draw_gate_i:
        ; build the source column table
        ld hl,gtab
        ld c,0
.tb:    ld a,(gstep)
        ld b,a
        ld a,c
        cp 6
        jr nc,.right
        add a,b                 ; left half: closed col x+k if < 6
        cp 6
        jr c,.cl
        jr .op
.right: sub b                   ; right half: closed col x-k if >= 6
        cp 6
        jr nc,.cl
.op:    ld a,c
        or 0x80
.cl:    ld (hl),a
        inc hl
        inc c
        ld a,c
        cp 12
        jr nz,.tb
        ; bitmap
        ld ix,gate_closed
        ld iy,gate_open
        ld b,5*8
.ln:    push bc
        ld a,b
        call yaddr
        ld a,l
        add a,10
        ld l,a
        call .row
        ld de,12
        add ix,de
        add iy,de
        pop bc
        inc b
        ld a,b
        cp 16*8
        jr nz,.ln
        ; attributes
        ld hl,ATTR+5*32+10
        ld b,11
.al:    push bc
        push hl
        call .row
        pop hl
        ld de,32
        add hl,de
        ld de,12
        add ix,de
        add iy,de
        pop bc
        djnz .al
        ret
; copy one 12 byte row to HL using gtab, sources IX (closed) / IY (open)
.row:   ld de,gtab
        ld b,12
.c:     ld a,(de)
        push de
        bit 7,a
        jr nz,.fo
        push ix
        pop de
        jr .fetch
.fo:    and 0x7F
        push iy
        pop de
.fetch: add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld a,(de)
        ld (hl),a
        inc hl
        pop de
        inc de
        djnz .c
        ret

; ---- music state on the menu --------------------------------------------------
show_mstate:
        ld hl,s_mon
        ld a,(musicon)
        or a
        jr nz,$+5
        ld hl,s_moff
        ld bc,0x0B1A            ; row 11, 64-col 26
        ld a,0x45
        jp print64_at

; ---- redefine keys ----------------------------------------------------------------
redefine:
        call blip
        call wait_release
        ; clear the inside of the gate: rows 5..15, cols 10..21
        ld b,5*8
.cl:    push bc
        ld a,b
        call yaddr
        ld a,l
        add a,10
        ld l,a
        ld b,12
.cz:    ld (hl),0
        inc l
        djnz .cz
        pop bc
        inc b
        ld a,b
        cp 16*8
        jr nz,.cl
        ld hl,ATTR+5*32+10
        ld b,11
.ca:    push bc
        ld b,12
.cb:    ld (hl),0x47
        inc hl
        djnz .cb
        ld bc,20
        add hl,bc
        pop bc
        djnz .ca
        ld hl,s_presskey
        ld bc,0x0516
        ld a,0x46
        call print64_at
        ld hl,redef_order
        ld b,5
        ld c,7                  ; screen row
.k:     push bc
        push hl
        ld a,(hl)               ; keytab slot
        push af
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        ld b,c
        ld c,24
        ld a,0x47
        call print64_at
        call getkey             ; D = port, E = mask, C = key index
        pop af
        add a,a
        ld l,a
        ld h,0
        push de
        ld de,keytab
        add hl,de
        pop de
        ld (hl),d
        inc hl
        ld (hl),e
        ld a,c
        add a,a
        ld l,a
        ld h,0
        ld de,knames
        add hl,de
        ld a,(hl)
        push hl
        call print64_char
        pop hl
        inc hl
        ld a,(hl)
        call print64_char
        call blip
        call wait_release
        pop hl
        inc hl
        inc hl
        inc hl
        pop bc
        inc c
        djnz .k
        ld b,50
.p:     halt
        djnz .p
        ld a,1
        ld (ctrl),a
        ld a,6
        ld (gstep),a
        call draw_gate
        jp show_mstate

; wait for a key: D = port high byte, E = bit mask, C = key number 0..39
getkey:
.w:     halt
        ld hl,krows
        ld c,0
        ld b,8
.r:     ld a,(hl)
        in a,(254)
        cpl
        and 0x1F
        jr nz,.got
        inc hl
        ld a,c
        add a,5
        ld c,a
        djnz .r
        jr .w
.got:   ld d,(hl)
        ld e,1
.f:     rra
        ret c
        sla e
        inc c
        jr .f

krows:  db 0xFE,0xFD,0xFB,0xF7,0xEF,0xDF,0xBF,0x7F
knames: db "CSZ X C V A S D F G Q W E R T 1 2 3 4 5 0 9 8 7 6 P O I U Y ENL K J H SPSSM N B "
redef_order:
        db 1
        dw s_kleft
        db 0
        dw s_kright
        db 3
        dw s_kup
        db 2
        dw s_kdown
        db 4
        dw s_kfire

black_attrs:
        ld hl,ATTR
        ld de,ATTR+1
        ld bc,767
        ld (hl),0
        ldir
        ret

; A = picture id: draw it with the empty panel below
show_pic_panel:
        push af
        call black_attrs
        pop af
        call show_pic
        ld a,(cfloor)
        push af
        call castle_floor
        pop af
        or a
        call nz,backdrop
        xor a
        ld (wvis),a
        ld b,17
        ld c,1
        ld a,0x4E               ; bright blue paper yellow ink: name bar
        call clear_rows
        ld b,18
        ld c,6
        ld a,0x47
        jp clear_rows

panel_title:
        ld b,17
        ld a,0x4E
        jp print_centre

; castle rooms: fill the cells marked as floor with the shared flagstones
; (unpacked into the bottom third, which the panel then clears)
castle_floor:
        ld hl,cfloor
        ld a,(hl)
        ld (hl),0
        or a
        ret z
        ld a,(ATTR+16*32)
        cp FRONT_MARK
        ret nz
        ld a,P_FLOOR
        ld de,0x5000
        call unpack_pic
        ld hl,ATTR+8*32         ; rows 8..15
.cell:  ld a,(hl)
        cp FLOOR_MARK
        jr z,.f
        cp FRONT_MARK
        jr nz,.n
.f:     ld a,l
        rlca
        rlca
        rlca
        and 7
        ld de,floor_attr
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld a,(de)
        ld (hl),a
        push hl
        ld e,l
        ld d,0x48
        ld h,0x50
        ld b,8
.k:     ld a,(hl)
        ld (de),a
        inc h
        inc d
        djnz .k
        pop hl
.n:     inc l
        jr nz,.cell
        ld hl,ATTR+16*32        ; row 16: the front edge, a 32 pixel pattern
        ld c,0
.r16:   ld a,(hl)
        cp FRONT_MARK
        jr nz,.n16
        ld (hl),0x10
        push hl
        ld a,c
        and 3
        ld e,a
        ld d,0
        ld hl,floor_r16
        add hl,de
        ld d,0x50
        ld e,c
        ld b,8
.k16:   ld a,(hl)
        ld (de),a
        inc hl
        inc hl
        inc hl
        inc hl
        inc d
        djnz .k16
        pop hl
.n16:   inc l
        inc c
        ld a,c
        cp 32
        jr nz,.r16
        ret
cfloor: db 0
curpic: db 0

; scenes with a shared backdrop: fill their blank cells (rows 0..15) from it.
; Each third is unpacked into the bottom third first (row 16 is kept aside).
backdrop:
        ld a,(curpic)
        ld e,a
        ld d,0
        ld hl,bd_fam
        add hl,de
        ld a,(hl)
        or a
        ret z
        dec a
        add a,a
        ld e,a
        ld hl,bd_pics
        add hl,de
        push hl
        ld hl,0x5000            ; keep row 16
        ld de,bd_save
        call .row16
        pop hl
        ld a,(hl)
        inc hl
        push hl
        ld de,0x5000
        call unpack_pic
        ld d,0x40
        call .merge
        pop hl
        ld a,(hl)
        ld de,0x5000
        call unpack_pic
        ld d,0x48
        call .merge
        ld hl,bd_save           ; row 16 back
        ld de,0x5000
        ld b,8
.r2:    push bc
        push de
        ld bc,32
        ldir
        pop de
        inc d
        pop bc
        djnz .r2
        ret
.row16: ld b,8
.r1:    push bc
        push hl
        ld bc,32
        ldir
        pop hl
        inc h
        pop bc
        djnz .r1
        ret
; D = the third to fill: blank cells there take the unpacked cell
.merge: ld e,0
.c:     ld h,d
        ld l,e
        ld b,8
        xor a
.z:     or (hl)
        inc h
        djnz .z
        or a                    ; (inc h set the flags)
        jr nz,.nx
        push de
        ld h,0x50
        ld l,e
        ld b,8
.cp:    ld a,(hl)
        ld (de),a
        inc h
        inc d
        djnz .cp
        pop de
.nx:    inc e
        jr nz,.c
        ret
bd_save: ds 256

; =============================================================================
;  Game
; =============================================================================
new_game:
        ld sp,STACKTOP
        ld hl,inv
        ld b,NINV
.ci:    ld (hl),0
        inc hl
        djnz .ci
        ld hl,flagarr
        ld de,flagarr+1
        ld bc,ARRSIZE-1
        ld (hl),0
        ldir
        xor a
        ld (room),a
        ld (coins),a
        ld (spikes),a
        ld (kicked),a
        ld (losses),a
        ld (rig),a
        ld (pdir),a
        ld (anim),a
        ld (nowurm),a
        ld (wvis),a
        ld (fl_on),a
        ld (fl_mode),a
        ld (fl_cnt),a
        ld (htimer),a
        ld a,HMAX
        ld (health),a
        ld a,40
        ld (px),a
        call enter_room
        ; fall into main loop

main_loop:
        halt
        call fl_frame
        call fl_touch
        call poll
        call music_key
        call falls_tick
        call item_tick
        call do_anim
        call do_candles
        call heat_tick
        call health_tick
        call sw_tick
        ld a,(inp)
        and 3
        jr nz,.walk
        ld a,(inp)
        and 12
        jr nz,.act
        ld a,(anim)
        or a
        jr z,.act
        xor a
        ld (anim),a
        jr .redraw
.walk:  ld a,(inp)
        rra
        jr nc,.left
        xor a
        ld (pdir),a
        ld a,(prow)
        cp 3
        ld a,(px)
        jr nc,.nog
        cp 120                  ; end of the gallery
        jr nc,.act
.nog:   cp 224
        jr nc,.exitr
        add a,4
        ld (px),a
        jr .stepped
.exitr: call whide
        call exit_right
        jr .act
.left:  ld a,1
        ld (pdir),a
        ld a,(px)
        cp 4
        jr c,.exitl
        sub 4
        ld (px),a
        jr .stepped
.exitl: call whide
        call exit_left
        jr .act
.stepped:
        ld hl,anim
        inc (hl)
        ld a,(hl)
        and 1
        call z,step_snd
.redraw:
        call wait_beam
        call whide
        call wshow
.act:   call wshow
        call in_castle
        jr z,.out
        call depth
        jr .nod
.out:   ld a,(press)
        bit 3,a
        jr z,.nod
        call whide
        call try_door
        jr .draw
.nod:   ld a,(press)
        bit 4,a
        jp z,main_loop
        call whide
        call action
.draw:  call wshow
        jp main_loop

; NZ if we're in the castle
in_castle:
        ld a,(room)
        cp R_CA
        jr c,.no
        cp R_CP+1
        jr nc,.no
        or 1
        ret
.no:    xor a
        ret

; castle: UP/DOWN walk back and forth across the floor; at the back wall UP
; goes through a door, at the front DOWN goes out of the front of the room
depth:
        ld a,(inp)
        and 12
        jr nz,.held
        ld a,1
        ld (dtimer),a
        ret
.held:  ld hl,dtimer
        dec (hl)
        ret nz
        ld (hl),3
        bit 3,a
        jr z,.down
        ld a,(prow)
        cp 1
        jr z,.back
        cp 3
        jr nz,.up
        ld a,(room)             ; the minstrels' gallery: up behind the banisters
        cp R_CO
        jr nz,.back
        ld a,(px)
        cp 121
        jr nc,.back
        ld a,3
.up:    dec a
        jr .move
.down:  ld a,(prow)
        cp 9
        jr z,.front
        inc a
.move:  push af
        call wait_beam
        call whide
        pop af
        ld (prow),a
        ld hl,anim
        inc (hl)
        call step_snd
        jp wshow
.back:  call find_door
        ret z
        call whide              ; (moves IX)
        call try_door
        jp wshow
.front: call find_front
        ret z
        call whide
        call find_front
        call nz,use_door
        jp wshow

; busy-wait so that drawing happens after the beam has passed Wormwood
wait_beam:
        ld bc,1480
.w:     dec bc
        ld a,b
        or c
        jr nz,.w
        ret

; Wormwood visibility
whide:  ld a,(wvis)
        or a
        ret z
        xor a
        ld (wvis),a
        jp prestore
wshow:  ld a,(wvis)
        or a
        ret nz
        ld a,(nowurm)
        or a
        ret nz
        inc a
        ld (wvis),a
        call psave
        call pdraw
        jp fg_over

; castle: put back any foreground furniture that Wormwood is standing behind.
; The pieces fill whole cells, so the background saved under him is copied back.
fg_over:
        call in_castle
        ret z
        ld a,(room)
        sub R_CA
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld ix,fgtab
        add ix,de
        call .one
        ld de,4
        add ix,de
.one:   ld a,(ix+0)
        cp 255
        ret z
        ld a,(ix+1)
        add a,(ix+3)
        ld b,a                  ; row below the piece
        ld a,(prow)
        add a,6                 ; row below Wormwood's feet
        cp b
        ret nc                  ; he's in front of it
        ld (fg_r1),a
        ld a,(prow)
        cp (ix+1)
        jr nc,$+5
        ld a,(ix+1)
        ld (fg_r0),a
        ld b,a
        ld a,(fg_r1)
        sub b
        ret z
        ret c
        add a,a
        add a,a
        add a,a
        ld (fg_lines),a
        ; columns
        ld a,(oldcol)
        add a,4
        ld c,a
        ld a,(ix+0)
        add a,(ix+2)
        cp c
        jr c,$+3
        ld a,c
        ld (fg_c1),a
        ld a,(oldcol)
        cp (ix+0)
        jr nc,$+5
        ld a,(ix+0)
        ld (fg_c0),a
        ld c,a
        ld a,(fg_c1)
        sub c
        ret z
        ret c
        ld (fg_n),a
        ; source in SAVEBUF: (first line - prow*8)*4 + (c0 - oldcol)
        ld a,(prow)
        ld b,a
        ld a,(fg_r0)
        sub b
        ld (fg_ar),a            ; attr row offset
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a                 ; *32 = lines*4
        ld b,a
        ld a,(oldcol)
        ld c,a
        ld a,(fg_c0)
        sub c
        ld (fg_dc),a
        add a,b
        ld (fg_src),a
        ld a,(fg_r0)
        add a,a
        add a,a
        add a,a
        ld (fg_y),a
.ln:    ld a,(fg_y)
        call yaddr
        ld a,(fg_c0)
        add a,l
        ld e,a
        ld d,h
        ld a,(fg_src)
        ld l,a
        ld h,SAVEBUF/256
        ld a,(fg_n)
        ld c,a
        ld b,0
        ldir
        ld a,(fg_src)
        add a,4
        ld (fg_src),a
        ld hl,fg_y
        inc (hl)
        ld hl,fg_lines
        dec (hl)
        jr nz,.ln
        ; attributes
        ld a,(fg_r0)
        ld b,a
        ld a,(fg_r1)
        sub b
        ld b,a
        ld a,(fg_r0)
.ar:    push bc
        push af
        call rowattr
        ld a,(fg_c0)
        add a,l
        ld e,a
        ld d,h
        ld a,(fg_ar)
        add a,a
        add a,a
        ld l,a
        ld a,(fg_dc)
        add a,l
        add a,192
        ld l,a
        ld h,SAVEBUF/256
        ld a,(fg_n)
        ld c,a
        ld b,0
        ldir
        ld hl,fg_ar
        inc (hl)
        pop af
        inc a
        pop bc
        djnz .ar
        ret

; the room of fire gets hotter and hotter
heat_tick:
        ld a,(room)
        cp R_BFIRE
        ret nz
        ld hl,(heat)
        inc hl
        ld (heat),hl
        ld a,h
        or a
        jr nz,.hot
        ld a,l
        cp 150
        ld hl,fi1
        jp z,show_msg
        cp 250
        ld hl,fi2
        jp z,show_msg
        ret
.hot:   ld a,l
        cp 100                  ; 356 loops
        ret nz
        call whide
        ld hl,fi3
        call say
        call whoosh
        ld a,R_BCLOAK
        ld b,200
        jp goto_room

; ---- room access ---------------------------------------------------------------
; IX = current room record
get_room:
        ld a,(room)
        add a,a
        ld l,a
        ld h,0
        ld de,room_table
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl
        pop ix
        ret

; A = flag number -> Z if not set (flag 0 = always set)
test_flag:
        or a
        jr z,.yes
        ld hl,flagarr
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        or a
        ret
.yes:   or 1
        ret

set_flag:
        ld hl,flagarr
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld (hl),1
        ret

; first visit to the current room? NZ = yes (and marks it)
firstvisit:
        ld hl,visited
        ld a,(room)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        or a
        jr nz,.no
        ld (hl),1
        or 1
        ret
.no:    xor a
        ret

; requirement byte A: 0 none, 1..63 flag, 0x80|item item held
; returns Z if NOT satisfied
check_req:
        or a
        jr z,.ok
        bit 7,a
        jr z,test_flag
        and 0x7F
        jp has_item
.ok:    or 1
        ret

; ---- inventory ---------------------------------------------------------------
; A = item -> NZ if held, HL points to slot
has_item:
        ld hl,inv
        ld b,NINV
.l:     cp (hl)
        jr z,.y
        inc hl
        djnz .l
        xor a
        ret
.y:     or 1
        ret

remove_item:
        call has_item
        ret z
        ld (hl),0
        ret

; A = item -> carry set if pockets full
add_item:
        ld c,a
        xor a
        call has_item
        jr z,.full
        ld (hl),c
        or a
        ret
.full:  scf
        ret

; ---- room drawing --------------------------------------------------------------
; A = room, B = x : go there
goto_room:
        ld (room),a
        ld a,b
        ld (px),a
        ; fall through
enter_room:
        ld hl,0
        ld (lastmsg),hl
        xor a
        ld (wvis),a
        ld hl,0
        ld (heat),hl
        call in_castle
        jr nz,$+7
        ld a,8
        ld (prow),a
        call area_song
        call draw_room_walkon
        call sw_draw
        call fl_spawn
        call get_room
        ld l,(ix+RM_DESC)
        ld h,(ix+RM_DESC+1)
        call force_msg
        call get_room
        ld l,(ix+RM_ENTER)
        ld h,(ix+RM_ENTER+1)
        ld a,h
        or l
        ret z
        jp (hl)

refresh_room:
        call draw_room
        call sw_draw
        xor a
        ld (wvis),a
        ld a,(fl_on)
        or a
        ret z
        ld a,1
        ld (fl_on),a            ; redraw the balloon, don't restore it
        ret

; draw the room, then let its character walk on
draw_room_walkon:
        call scroll_prep
        ld a,1
        ld (walkin),a
        call draw_room
        xor a
        ld (walkin),a
        ld (wvis),a
        call scroll_run
        call save_strip         ; the background without the item, for Headcase
        call draw_item
        jp npc_walk_on

; A = character row -> HL = its first line on the normal (nrow) or shadow (srow) screen
srow:   call nrow
        set 7,h
        ret
nrow:   push de
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,LINETAB
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        pop de
        ret
; copy the 8 lines of a character row, HL -> DE
cp8:    ld a,8
.l:     push hl
        push de
        ld bc,32
        ldir
        pop de
        pop hl
        inc h
        inc d
        dec a
        jr nz,.l
        ret

; ---- scrolling onto the next room ---------------------------------------------------
; The old room is copied to the 128K shadow screen (bank 7) and shown while the
; new room is drawn on the normal screen; then it slides in over the old one.
scroll_prep:
        ld a,(scrolldir)
        or a
        ret z
        di
        ld a,7
        call setbank
        ld hl,0x4000
        ld de,0xC000
        ld bc,6912
        ldir
        ld a,8
        ld (scrbit),a
        ld a,7
        call setbank            ; show the shadow screen
        xor a
        call setbank
        ei
        ret

scroll_run:
        ld a,(scrolldir)
        or a
        ret z
        ld c,a
        xor a
        ld (scrolldir),a
        ld a,7
        call setbank            ; (interrupts stay on: the ISR keeps the paging)
        push bc
        ; the panel (lines 136..191 and its attributes) changes at once
        ld hl,0x5000+0x0E0      ; line 136 = third 2, char row 1
        ld b,136
.pn:    push bc
        ld a,b
        call yaddr
        ld d,h
        ld e,l
        set 7,d
        ld bc,32
        ldir
        pop bc
        inc b
        ld a,b
        cp 192
        jr nz,.pn
        ld hl,ATTR+17*32
        ld de,0xD800+17*32
        ld bc,7*32
        ldir
        pop bc
        ld a,c
        cp 3
        jp nc,.vert
        ; ---- sideways, 2 columns a step ----
        ld (sc_dir),a
        ld a,1
        ld (sc_k),a
.hs:    halt
        ld c,0
.hr:    ld a,c
        call nrow               ; HL = new room, line 0 of character row C
        ld b,8
.hk:    push bc
        push hl
        ld d,h
        ld e,l
        set 7,d                 ; DE = the same line on the shadow screen
        call .hrow
        pop hl
        inc h
        pop bc
        djnz .hk
        push bc                 ; and the row's attributes straight after
        ld a,c
        call rowattr
        ld d,h
        ld e,l
        set 7,d
        call .hrow
        pop bc
        inc c
        ld a,c
        cp 17
        jr nz,.hr
        ld a,(sc_k)
        inc a
        ld (sc_k),a
        cp 17
        jr nz,.hs
        jp .end
; HL = new row start, DE = shadow row start: shift by 2 and bring in 2 new bytes
.hrow:  ld a,(sc_dir)
        dec a
        jr nz,.hleft
        push hl                 ; from the right: shadow <- shadow+2
        ld h,d
        ld l,e
        inc l
        inc l
        ld bc,30
        ldir                    ; DE = shadow+30
        pop hl
        ld a,(sc_k)
        add a,a
        sub 2
        add a,l
        ld l,a                  ; new + 2k-2
        ldi
        ldi
        ret
.hleft: push hl                 ; from the left: shadow+2 <- shadow
        ld a,e
        add a,31
        ld e,a
        ld h,d
        ld l,e
        dec l
        dec l
        ld bc,30
        lddr                    ; DE = shadow+1
        pop hl
        ld a,(sc_k)
        add a,a
        neg
        add a,33
        add a,l
        ld l,a                  ; new + 33-2k
        ldd
        ldd
        ret
        ; ---- up/down, 8 lines (one character row) a step ----
.vert:  ld (sc_dir),a
        ld a,1
        ld (sc_k),a
.vs:    halt
        ld a,(sc_dir)
        cp 3
        jr nz,.fromb
        ; new room comes down from the top: rows 0..15 move down to 1..16
        ld c,16
.vd:    ld a,c
        call srow
        push hl
        ld a,c
        dec a
        call srow
        pop de
        push bc
        call cp8
        pop bc
        ld a,c
        dec a
        call .attr
        dec c
        jr nz,.vd
        ld a,(sc_k)             ; row 0 <- new row 17-k
        neg
        add a,17
        ld e,0
        jr .vnew
.fromb: ld c,0                  ; new room comes up from the bottom
.vu:    ld a,c
        call srow
        push hl
        ld a,c
        inc a
        call srow
        pop de
        push bc
        call cp8
        pop bc
        ld a,c
        inc a
        call .attr
        inc c
        ld a,c
        cp 16
        jr nz,.vu
        ld a,(sc_k)             ; row 16 <- new row k-1
        dec a
        ld e,16
; A = new room row, E = shadow row
.vnew:  ld (sc_src),a
        ld a,e
        ld (sc_dst),a
        call srow
        push hl
        ld a,(sc_src)
        call nrow
        pop de
        call cp8
        ld a,(sc_src)
        call rowattr
        push hl
        ld a,(sc_dst)
        call rowattr
        set 7,h
        ex de,hl
        pop hl
        ld bc,32
        ldir
        ld a,(sc_k)
        inc a
        ld (sc_k),a
        cp 18
        jp nz,.vs
        jr .end
; shadow attribute row A -> shadow row C
.attr:  push bc
        call rowattr
        set 7,h
        push hl
        ld a,c
        call rowattr
        set 7,h
        ex de,hl
        pop hl
        ld bc,32
        ldir
        pop bc
        ret
.end:   halt
        xor a
        ld (scrbit),a
        jp setbank              ; normal screen and bank 0 again

draw_room:
        call get_room
        ld a,(ix+RM_ALT)
        cp 255
        jr z,.main
        ld a,(ix+RM_ALTFLAG)
        call test_flag
        jr z,.main
        call get_room
        ld a,(ix+RM_ALT)
        jr .pic
.main:  call get_room
        ld a,(ix+RM_PIC)
.pic:   ld hl,cfloor
        ld (hl),1
        ld (curpic),a
        call show_pic_panel
        xor a
        ld (animf),a
        ld (animt),a
        call get_room
        ld l,(ix+RM_NAME)
        ld h,(ix+RM_NAME+1)
        call panel_title
        ld bc,0x0800
        ld de,0x0620
        call norm_block
        ld a,(walkin)
        or a
        call z,save_strip       ; (after a scroll it's saved once the scroll is done)
        ld a,(walkin)
        or a
        call z,draw_item        ; (after a scroll: drawn once the strip is saved)
        ld a,(walkin)
        or a
        call z,draw_npc
        call draw_status
        ld hl,(lastmsg)
        ld a,h
        or l
        ret z
        ld de,0
        ld (lastmsg),de
        jp force_msg

; IY = npc record or Z if none visible
get_npc:
        call get_room
        ld a,(ix+RM_NPC)
        cp 255
        jr z,.none
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl               ; *2
        add hl,hl               ; *4
        add hl,hl               ; *8
        add hl,hl               ; *16
        add hl,de               ; *17
        ld de,npc_table
        add hl,de
        push hl
        pop iy
        ld a,(iy+14)            ; appear flag
        call test_flag
        jr z,.none
        ld a,(iy+7)             ; vanish?
        or a
        jr z,.vis
        ld a,(iy+6)
        call test_flag
        jr nz,.none
.vis:   or 1
        ret
.none:  xor a
        ret

draw_npc:
        call get_npc
        ret z
        ld a,(iy+0)
; IY = npc, A = x: fast masked blit (pre-shifted copy for x&4); the sprites are in bank 7
draw_npc_x:
        push af
        ld l,(iy+1)             ; (the record may be above 0xC000: read it first)
        ld h,(iy+2)
        ld (.spr+1),hl
        ld a,(iy+3)
        ld (.ink+1),a
        ld a,(curport)
        ld (.rp+1),a
        or 7
        ld (curport),a
        ld bc,0x7FFD
        out (c),a
        pop af
        call .go
.rp:    ld a,0
        ld (curport),a
        ld bc,0x7FFD
        out (c),a
        ret
.go:    ld (spr_x),a
        rrca
        rrca
        rrca
        and 31
        ld (.col+1),a
.spr:   ld hl,0
        ld a,(spr_x)
        and 4
        ld a,3
        jr z,.ns
        ld de,240
        add hl,de
        ld a,4
.ns:    ld (.w+1),a
        ex de,hl                ; DE = sprite rows (mask,gfx pairs)
        ld ix,LINETAB+NPC_Y*2
        ld b,40
.row:   ld a,(ix+0)
.col:   add a,0
        ld l,a
        ld h,(ix+1)
        inc ix
        inc ix
.w:     ld c,3
.b:     ld a,(de)
        and (hl)
        inc de
        ex de,hl
        or (hl)
        ex de,hl
        inc de
        ld (hl),a
        inc l
        dec c
        jr nz,.b
        djnz .row
        ld a,(spr_x)
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld b,9
        ld de,0x0503
.ink:   ld a,0
        jp ink_block

; ---- characters walking on and off ------------------------------------------------
; keep a copy of screen lines 72..111 (and their attributes) without the character
save_strip:
        ld a,7
        call setbank
        ld de,npcstrip
        ld b,72
.l:     push bc
        push de
        ld a,b
        call yaddr
        pop de
        ld bc,32
        ldir
        pop bc
        inc b
        ld a,b
        cp 112
        jr nz,.l
        ld hl,ATTR+9*32
        ld bc,160
        ldir
        xor a
        jp setbank

; put back the 4 columns under x = A
restore_cols:
        push af
        ld a,7
        call setbank
        pop af
        call .go
        xor a
        jp setbank
.go:    rrca
        rrca
        rrca
        and 31
        ld c,a
        ld a,32
        sub c
        cp 4
        jr c,$+4
        ld a,4
        ld (.w1+1),a
        ld (.w2+1),a
        ld e,c
        ld d,0
        ld hl,npcstrip
        add hl,de
        ld ix,LINETAB+72*2
        ld b,40
.l:     push bc
        push hl
        ld a,(ix+0)
        add a,c
        ld e,a
        ld d,(ix+1)
        inc ix
        inc ix
.w1:    ld bc,4
        ldir
        pop hl
        ld de,32
        add hl,de
        pop bc
        djnz .l
        ; attributes, rows 9..13 (HL now = npcstrip+1280+col)
        push hl
        ld hl,ATTR+9*32
        ld b,0
        add hl,bc
        ex de,hl
        pop hl
        ld b,5
.a:     push bc
        push hl
        push de
.w2:    ld bc,4
        ldir
        pop hl
        ld bc,32
        add hl,bc
        ex de,hl
        pop hl
        add hl,bc
        pop bc
        djnz .a
        ret

; the room's character (if any) walks on from the nearer edge
npc_walk_on:
        call get_npc
        ret z
        ld a,(iy+0)
        cp 120
        ld a,232
        jr nc,npc_walk_from
        xor a
; IY = npc, A = starting x: walk to its place (x = (iy+0))
npc_walk_from:
        ld (npcx),a
        ld a,(wvis)
        ld (wwas),a
        call npc_walk_off.near
        call nz,whide
        ld a,(npcx)
        call draw_npc_x
        call npc_walk_off.show
.lp:    halt
        halt
        ld a,(npcx)
        cp (iy+0)
        ret z
        push af
        call npc_walk_off.near
        call nz,whide
        ld a,(npcx)
        call restore_cols
        call item_again
        pop af
        ld a,(npcx)
        jr c,.inc
        sub 4
        jr .st
.inc:   add a,4
.st:    ld (npcx),a
        call draw_npc_x
        call npc_walk_off.show
        call step_snd
        jr .lp

; redraw the room's item (it may have been walked over), keeping IY
item_again:
        push iy
        call draw_item
        pop iy
        ret

; IY = npc: it walks off to the nearer edge
npc_walk_off:
        ld a,(wvis)
        ld (wwas),a
        ld a,(iy+0)
        ld (npcx),a
.lp:    halt
        call .near
        call nz,whide
        ld a,(npcx)
        call restore_cols
        call item_again
        ld a,(iy+0)
        cp 120
        ld a,(npcx)
        jr c,.left
        cp 232
        jr nc,.done
        add a,4
        jr .st
.left:  or a
        jr z,.done
        sub 4
.st:    ld (npcx),a
        call draw_npc_x
        call .show
        call step_snd
        halt
        jr .lp
.done:
.show:  ld a,(wwas)
        or a
        ret z
        ld a,(wvis)
        or a
        ret nz
        push iy
        call wshow
        pop iy
        ret
; NZ if the character (at npcx, next step either side) is near Wormwood's columns
.near:  ld a,(npcx)
        rrca
        rrca
        rrca
        and 31
        ld c,a
        call pcol
        sub c
        jr nc,$+4
        neg
        cp 6
        jr nc,.far
        or 1
        ret
.far:   xor a
        ret

; ---- Headcase fetches an item for us and puts it in his case ------------------------
hc_fetch:
        call wshow
        ld hl,npc_table         ; Headcase is character 0
        ld de,hcrec
        ld bc,NPCSIZE
        ldir
        call get_room
        ld a,(ix+RM_ITEMX)
        sub 4
        jr nc,$+3
        xor a
        and 0xFC
        cp 232
        jr c,$+4
        ld a,232
        ld (hcrec),a
        ld iy,hcrec
        ld b,a
        ld a,(px)
        cp b                    ; item right of Wormwood: come from the right
        ld a,232
        jr c,.s
        xor a
.s:     call npc_walk_from
        ld a,(hcq)
        inc a
        and 3
        ld (hcq),a
        add a,a
        ld l,a
        ld h,0
        ld de,hc_lines
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call say
        ; the item vanishes into the case
        call mark_taken
        ld iy,hcrec
        ld a,(wvis)
        ld (wwas),a
        ld a,(hcrec)
        ld (npcx),a
        call npc_walk_off.near
        call nz,whide
        ld a,(hcrec)
        call restore_cols
        ld a,(hcrec)
        call draw_npc_x
        call npc_walk_off.show
        call click
        ld iy,hcrec
        jp npc_walk_off

hc_lines:
        dw hcf1, hcf2, hcf3, hcf4

mark_taken:
        ld hl,taken
        ld a,(room)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld (hl),1
        ret

; returns Z if no visible item, else A=item
room_item:
        call get_room
        ld a,(ix+RM_ITEM)
        or a
        ret z
        ld hl,taken
        ld a,(room)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        or a
        jr nz,.no
        ld a,(ix+RM_ITEMFLAG)
        call test_flag
        ret z
        ld a,(ix+RM_ITEM)
        or a
        ret
.no:    xor a
        ret

; A = item (1..) -> IY = item record
item_rec:
        dec a
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,de               ; *5
        ld de,item_table
        add hl,de
        push hl
        pop iy
        ret

draw_item:
        call room_item
        ret z
        call item_rec
        call get_room
        ld a,(ix+RM_ITEMX)
        ld (spr_x),a
        push af
        ld a,ITEM_Y
        ld (spr_y),a
        ld a,16
        ld (spr_h),a
        ld a,2
        ld (spr_w),a
        xor a
        ld (spr_flip),a
        ld l,(iy+0)
        ld h,(iy+1)
        push hl
        pop ix
        push iy
        call draw_sprite
        pop iy
        pop af
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld b,12
        ld de,0x0202
        ld a,(iy+2)
        jp ink_block

; ---- status lines: inventory, tokens, spikes -------------------------------------
draw_status:
        ld b,22
        ld c,2
        ld a,0x47
        call clear_rows
        ld hl,inv
        ld c,0                  ; column
        ld b,NINV
.s:     push bc
        push hl
        ld a,(hl)
        or a
        jr z,.empty
        push bc
        call item_rec
        pop bc
        ld a,c
        add a,a
        add a,a
        add a,a
        ld (spr_x),a
        ld a,176
        ld (spr_y),a
        ld a,16
        ld (spr_h),a
        ld a,2
        ld (spr_w),a
        xor a
        ld (spr_flip),a
        push bc
        ld l,(iy+0)
        ld h,(iy+1)
        push hl
        pop ix
        push iy
        call draw_sprite
        pop iy
        pop bc
        ld b,22
        ld de,0x0202
        ld a,(iy+2)
        call ink_block
.empty: pop hl
        pop bc
        inc hl
        inc c
        inc c
        inc c
        djnz .s
        ld hl,s_tokens
        ld bc,0x1630
        ld a,0x46
        call print64_at
        ld a,' '
        call print64_char
        ld a,(coins)
        call print64_num2
        ld hl,s_spikes
        ld bc,0x1730
        ld a,0x45
        call print64_at
        ld a,' '
        call print64_char
        ld a,(spikes)
        add a,'0'
        call print64_char
        ld a,'/'
        call print64_char
        ld a,'4'
        call print64_char
        jp draw_health

; ---- moving between rooms ---------------------------------------------------------
exit_right:
        call get_room
        ld a,(ix+RM_RIGHT)
        cp 255
        jr z,cant_go
        ld c,a
        ld a,(ix+RM_RREQ)
        push bc
        call check_req
        pop bc
        jp z,blocked
        ld a,1
        ld (scrolldir),a
        ld a,c
        ld b,4
        jp goto_room

exit_left:
        call get_room
        ld a,(ix+RM_LEFT)
        cp 255
        jr z,cant_go
        ld c,a
        ld a,(ix+RM_LREQ)
        push bc
        call check_req
        pop bc
        jp z,lblocked
        ld a,2
        ld (scrolldir),a
        ld a,c
        ld b,220
        jp goto_room

cant_go:
        ld hl,msg_cantgo
        jp show_msg

; flicker the candle flames
do_candles:
        ld hl,candt
        inc (hl)
        ld a,(hl)
        and 3
        ret nz
        call get_room
        ld l,(ix+RM_CAND)
        ld h,(ix+RM_CAND+1)
        ld a,h
        or l
        ret z
        ld b,(hl)
        inc hl
.c:     push bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        call rnd3
        ld l,a
        add a,a
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld bc,flames
        add hl,bc
        ld b,8
.f:     ld a,(hl)
        ld (de),a
        inc hl
        inc d
        djnz .f
        pop hl
        pop bc
        djnz .c
        ret

; A = random 0..2
rnd3:   ld a,r
        ld c,a
        ld a,(candt)
        add a,c
        and 3
        cp 3
        ret c
        xor a
        ret

flames: db 0x10,0x10,0x38,0x38,0x7C,0x7C,0x38,0x10
        db 0x08,0x18,0x18,0x3C,0x7C,0x7C,0x38,0x10
        db 0x20,0x30,0x30,0x78,0x7C,0x7C,0x38,0x10
blocked:
        call get_room
        ld l,(ix+RM_BLOCK)
        ld h,(ix+RM_BLOCK+1)
        jp show_msg
lblocked:
        call get_room
        ld l,(ix+RM_LBLOCK)
        ld h,(ix+RM_LBLOCK+1)
        jp show_msg

; player centre in A
pcentre:
        ld a,(px)
        add a,12
        ret

; find door under the player: Z if none, else IX = door record
find_door:
        call get_room
        ld de,RM_DOORS
        add ix,de
        ld b,NDOORS
.d:     ld a,(ix+0)
        cp 255
        jr z,.nx
        ld a,(ix+7)
        or a
        jr z,.x                 ; outdoor doors and hooks: any time
        call in_castle
        jr z,.x                 ; (the castle gate, from outside)
        ld a,(ix+7)
        rla
        jr c,.nx                ; castle front exit: only DOWN at the front
        ld a,(prow)
        cp 4
        jr nc,.nx               ; castle doors: walk right up to them
.x:     ld c,(ix+0)
        call pcentre
        cp c
        jr c,.nx
        cp (ix+1)
        jr nc,.nx
        or 1
        ret
.nx:    ld de,DOORSIZE
        add ix,de
        djnz .d
        xor a
        ret

; castle: the door out of the front of the room (NZ, IX) if any
find_front:
        call get_room
        ld de,RM_DOORS
        add ix,de
        ld b,NDOORS
.d:     ld a,(ix+0)
        cp 255
        jr z,.nx
        bit 7,(ix+7)
        ret nz
.nx:    ld de,DOORSIZE
        add ix,de
        djnz .d
        xor a
        ret

try_door:
        call find_door
        ret z
use_door:
        ld a,(ix+4)
        push ix
        call check_req
        pop ix
        jr nz,.go
        push ix
        ld a,(ix+4)             ; Hoot's door with the RADIO TIMES in your pocket:
        cp F_HOOT               ; hand it over to him there and then
        jr nz,.no
        ld a,I_NEWSPAPER
        call has_item
        jr z,.no
        call get_npc
        jr z,.no
        pop ix
        jp talk
.no:    pop ix
        ld l,(ix+5)
        ld h,(ix+6)
        jp show_msg
.go:    ld a,(ix+2)
        cp 0xC0
        jr nc,.hook
        cp 0x80
        jr z,.m1
        cp 0x81
        jr z,.m2
        cp 0x82
        jp z,hilo
        cp 0x83
        jp z,catch
        ld b,(ix+3)
        ld c,(ix+7)
        push af
        push bc
        call blip
        pop bc
        pop af
        jp door_go
.m1:    ld a,(ix+3)
        ld (px),a
        ld a,1
        jp machine
.m2:    ld a,2
        jp machine
.hook:  sub 0xC0
        add a,a
        ld l,a
        ld h,0
        ld de,hook_table
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)

; A = room, B = x, C = castle arrival byte: through a door
door_go:
        push af
        ld a,c
        or a
        ld a,3
        jr z,.sd
        ld a,c
        and 15
        ld (prow),a
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 7
.sd:    ld (scrolldir),a
        pop af
        jp goto_room

; ---- FIRE: pick up, talk/give, door, Zen or a quip ----------------------------
action:
        ld a,(fl_mode)          ; Suds's bubbles come first
        or a
        call nz,fl_try
        ret nz
        call room_item
        jr z,.npc
        ld c,a
        ld a,(ix+RM_ITEMX)
        add a,8
        ld b,a
        call pcentre
        sub b
        jr nc,$+4
        neg
        cp 20
        jr nc,.npc
        ld a,c
        jp pick_up
.npc:   call get_npc
        jr z,.door
        ld a,(iy+0)
        add a,12
        ld b,a
        call pcentre
        sub b
        jr nc,$+4
        neg
        cp 36
        jr c,.talk
        ld a,(iy+6)             ; further away: still hand over what they want,
        call test_flag          ; if you have it and they haven't had it yet
        jr nz,.door
        ld a,(iy+4)
        or a
        jr z,.door
        push iy
        call has_item
        pop iy
        jr z,.door
.talk:  jp talk
.door:  call fl_try               ; a balloon overhead?
        ret nz
        call find_door
        jp nz,use_door
        ; Zen gives a hint every other time
        ld a,I_ZEN
        call has_item
        jr z,.quip
        ld hl,zenflip
        ld a,(hl)
        xor 1
        ld (hl),a
        jr z,.quip
        call get_room
        ld l,(ix+RM_ZEN)
        ld h,(ix+RM_ZEN+1)
        ld a,(hl)
        or a
        jp nz,force_msg
.quip:  ld a,(quip)
        inc a
        and 15
        ld (quip),a
        add a,a
        ld l,a
        ld h,0
        ld de,quips
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp show_msg

pick_up:
        ld c,a
        cp I_TOKENS
        jr z,.ok
        cp I_SPIKEB
        jr c,.room
        cp I_SPIKEG+1
        jr c,.ok
.room:  push bc                 ; a thing: is there room in the pockets?
        xor a
        call has_item
        pop bc
        jr nz,.ok
        ld hl,msg_pockets
        jp show_msg
.ok:    push bc
        call room_item_msg
        ld (pk_msg),hl
        call hc_fetch
        pop bc
        ld a,c
        cp I_TOKENS
        jr nz,.spk
        ld a,(coins)
        add a,3
        ld (coins),a
        jr .taken
.spk:   cp I_SPIKEB
        jr c,.thing
        cp I_SPIKEG+1
        jr nc,.thing
        ld hl,spikes
        inc (hl)
        jr .taken
.thing: call add_item
.taken: call draw_status
        ld hl,(pk_msg)
        call force_msg
        ld hl,jingle_got
        jp tune

; message for the room's item -> HL
room_item_msg:
        call get_room
        ld a,(ix+RM_ITEM)
        call item_rec
        ld l,(iy+3)
        ld h,(iy+4)
        ret

; IY = npc record
talk:
        ld l,(iy+15)
        ld h,(iy+16)
        ld a,h
        or l
        jr z,.std
        jp (hl)
.std:   ld a,(iy+6)
        call test_flag
        jr z,.notyet
        ld l,(iy+12)
        ld h,(iy+13)
        ld a,(hl)
        or a
        jr nz,.say
        ld l,(iy+10)
        ld h,(iy+11)
.say:   jp force_msg
.notyet:
        ld a,(iy+4)
        or a
        jr z,.deal
        push iy
        call has_item
        pop iy
        jr nz,.deal
        ld l,(iy+8)
        ld h,(iy+9)
        jp show_msg
.deal:  ld a,(iy+4)
        or a
        jr z,.nowant
        push iy
        call remove_item
        pop iy
.nowant:
        ld a,(iy+5)
        or a
        jr z,.nogive
        push iy
        call add_item
        pop iy
.nogive:
        ld l,(iy+10)
        ld h,(iy+11)
        push iy
        call sayw
        call draw_status
        pop iy
        push iy
        call npc_walk_off
        pop iy
        ld a,(iy+6)
        call set_flag
        ld hl,jingle_win
        jp tune

        include "hooks.asm"
        include "balloon.asm"
        include "health.asm"
        include "arcade.asm"
        include "sweets.asm"

; =============================================================================
;  Fruit machines   (A = 1 laundrette WASH 'N' WIN, 2 hyperactive podual)
; =============================================================================
        include "part_m.asm"

; =============================================================================
;  Ending
; =============================================================================
game_won:
        ld sp,STACKTOP
        ld a,4
        call play_song
        call black_attrs
        ld a,P_ENDSKY
        call show_pic
        call shadow_save        ; a clean copy of the sky to draw over
        ; ---- Wormwood floats down under his parachute, swaying
        ld a,1
        ld (wfront),a
        ld (wvis),a
        ld a,24
        ld (eline),a
.fall:  call .pos
        call .chute
        call pdraw
        halt
        halt
        call .clear
        ld hl,eline
        inc (hl)
        ld a,(hl)
        cp END_LAND
        jr c,.fall
        ; ---- landed: the parachute drops away
        call .pos
        call pdraw
        call click
        ld b,25
.p1:    halt
        djnz .p1
        ; ---- fireworks
        ld hl,fw_list
        ld b,9
.fw:    push bc
        push hl
        call firework
        pop hl
        inc hl
        inc hl
        inc hl
        pop bc
        djnz .fw
        xor a
        ld (wyoff),a
        ld (wfront),a
        ; ---- the story ends
        ld b,20
        ld c,1
        ld a,0x4E
        call clear_rows
        ld hl,s_win1
        ld b,20
        ld a,0x4E
        call print_centre
        ld hl,s_win2
        call endmsg
        call wait_or_key
        ld hl,s_win3
        call endmsg
        ld hl,jingle_win
        call tune
        call wait_or_key
        ld hl,s_win4
        call endmsg
        call wait_or_key
        ; ---- the logo screen
        call black_attrs
        ld a,P_HOME
        call show_pic
        call wait_key
        ld a,255
        ld (cursong),a
        jp title

; px and prow/wyoff from eline, with a gentle sway
.pos:   ld a,(eline)
        rrca
        rrca
        rrca
        and 7
        ld hl,.sway
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ld (px),a
        ld a,(eline)
        and 7
        ld (wyoff),a
        ld a,(eline)
        rrca
        rrca
        rrca
        and 31
        ld (prow),a
        ret
.sway:  db 112,116,120,116,112,108,104,108

; put the sky back where he and the parachute were (lines eline-24 .. eline+47)
.clear: ld a,(px)
        rrca
        rrca
        rrca
        and 31
        dec a
        ld c,a
        ld a,(eline)
        sub 24
        ld b,72
        ld e,6
        push bc
        call shadow_rest
        pop bc
        ld a,(eline)            ; and the colours of those rows
        sub 24
        rrca
        rrca
        rrca
        and 31
        ld d,c
        ld e,6
        ld b,10
        jp shadow_attr

; the parachute: 5 bytes x 24 lines OR'd in above him, red and white stripes
.chute: ld a,(px)
        sub 4
        ld c,a
        and 4
        ld de,canopy0
        jr z,$+5
        ld de,canopy4
        ld a,c
        rrca
        rrca
        rrca
        and 31
        ld (.ccol),a
        ld a,(eline)
        sub 24
        ld b,24
.cl:    push bc
        push af
        push de
        call yaddr
        pop de
        ld a,(.ccol)
        add a,l
        ld l,a
        ld b,5
.cb:    ld a,(de)
        or (hl)
        ld (hl),a
        inc de
        inc l
        djnz .cb
        pop af
        inc a
        pop bc
        djnz .cl
        ld a,(eline)            ; colour the dome's rows
        sub 24
        rrca
        rrca
        rrca
        and 31
        ld b,4
.ca:    push bc
        push af
        call rowattr
        ld a,(.ccol)
        add a,l
        ld l,a
        ld a,b
        cp 3
        ld a,0x42               ; the dome: red and white stripes
        ld e,0x05
        jr nc,.cs
        ld a,0x47               ; the strings: white
        ld e,0
.cs:    ld b,5
.cc:    ld (hl),a
        inc l
        xor e
        djnz .cc
        pop af
        inc a
        pop bc
        djnz .ca
        ret
.ccol:  db 0

; HL -> x, y, ink: one firework bursting there
firework:
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)
        ld (.ink),a
        ld (.cx),bc
        ; colour the black-paper cells around it
        ld a,b
        sub 24
        rrca
        rrca
        rrca
        and 31
        ld (.r0),a
        ld a,c
        sub 24
        rrca
        rrca
        rrca
        and 31
        ld (.c0),a
        ld a,(.r0)
        ld b,8
.ar:    push bc
        push af
        cp 20
        jr nc,.an
        call rowattr
        ld a,(.c0)
        add a,l
        ld l,a
        ld b,7
.ac:    ld a,(hl)
        and 0x38
        jr nz,.as
        ld a,(.ink)
        ld (hl),a
.as:    inc l
        djnz .ac
.an:    pop af
        inc a
        pop bc
        djnz .ar
        call pop_snd
        ld hl,fw_ring           ; the rays shoot out ...
        ld b,8
.ring:  push bc
        call .draw
        halt
        halt
        pop bc
        djnz .ring
        ld b,12
.hold:  halt
        djnz .hold
        ld hl,fw_ring           ; ... and fade from the middle
        ld b,8
.fade:  push bc
        call .draw
        halt
        pop bc
        djnz .fade
        ; colours back
        ld a,(.r0)
        cp 20
        ret nc
        ld c,a
        ld a,20
        sub c
        cp 8
        jr c,$+4
        ld a,8
        ld b,a
        ld a,(.c0)
        ld d,a
        ld e,7
        ld a,c
        jp shadow_attr
; XOR the 16 points of the ring at HL
.draw:  ld b,16
.pt:    push bc
        ld a,(.cx)
        add a,(hl)
        ld c,a
        inc hl
        ld a,(.cx+1)
        add a,(hl)
        inc hl
        cp 160
        jr nc,.skip
        push hl
        call yaddr
        ld a,c
        rrca
        rrca
        rrca
        and 31
        add a,l
        ld l,a
        ld a,c
        and 7
        ld de,.bits
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld a,(de)
        xor (hl)
        ld (hl),a
        pop hl
.skip:  pop bc
        djnz .pt
        ret
.bits:  db 128,64,32,16,8,4,2,1
.cx:    dw 0
.ink:   db 0
.r0:    db 0
.c0:    db 0

eline:  db 0
fw_list:
        db 48,48,0x42, 216,64,0x46, 128,32,0x44, 80,72,0x43, 160,32,0x45
        db 88,24,0x47, 112,56,0x46, 160,64,0x42, 64,32,0x45
        include "gen/ending.asm"
        include "gen/floor.asm"

; message on rows 21..23 of the ending screen
endmsg: push hl
        ld b,21
        ld c,3
        ld a,0x47
        call clear_rows
        pop hl
        ld b,21
        ld c,0
        ld a,0x47
        jp print64_at

; =============================================================================
        include "dzx0_standard.asm"
        include "gen/sprites.asm"
        include "gen/tables.asm"
        include "gen/text.asm"
        include "gen/mainpics.asm"

; arrays and buffers
flagarr:  ds 64
taken:    ds 64
visited:  ds 64
swtaken:  ds 64                 ; 1 = this room's sweet has been eaten
ARRSIZE   equ $-flagarr
gtab:     ds 12
hcrec:    ds 17
pk_msg:   dw 0

code_end:
        ASSERT code_end <= 0xFFF4, "Out of memory"
        ORG 0xFFF4
        jp isr
        ORG 0xFFFF
        db 0x18                 ; JR -> 0xFFF4 (operand is ROM byte 0xF3)

        include "gen/banks.asm"

        SAVESNA "wormwood.sna", start
        DISPLAY "code_end = ", /H, code_end
        DISPLAY "free = ", /D, 0xFFF4-code_end
