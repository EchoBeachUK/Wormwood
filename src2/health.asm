; =============================================================================
;  Health and stamina (round 4)
;  Wormwood's health drains slowly, faster while he walks. Balloons carrying
;  MINCE PIES drift across the top of many rooms: stand under one and press
;  FIRE to pop it and catch the pie. The balloon flies in the strip above
;  Wormwood's head, so it never overlaps him: it is redrawn every 4th frame,
;  straight after the interrupt, from a saved copy of the background.
; =============================================================================
HMAX     equ 48
FL_H     equ 24

; ---- health ---------------------------------------------------------------------
health_tick:
        ld a,(inp)
        and 3
        ld a,1
        jr z,$+4
        ld a,3                  ; walking is hungry work
        ld hl,htimer
        add a,(hl)
        ld (hl),a
        ret nc
        ld a,(health)
        or a
        jr z,.faint
        dec a
        ld (health),a
        push af
        call draw_health
        pop af
        cp 12
        ret nz
        ld hl,msg_hungry
        jp show_msg
.faint: call whide
        ld hl,msg_faint
        call say
        ld a,24
        ld (health),a
        call draw_health
        jp wshow

; A = amount
add_health:
        ld hl,health
        add a,(hl)
        cp HMAX+1
        jr c,$+4
        ld a,HMAX
        ld (hl),a
; the bar under HEALTH: row 23, columns 18..23, one pixel per point
draw_health:
        ld hl,s_health
        ld bc,0x1624
        ld a,0x47
        call print64_at
        ld a,(health)
        ld c,a
        ld e,0x44
        cp 24
        jr nc,.ink
        ld e,0x46
        cp 12
        jr nc,.ink
        ld e,0x42
.ink:   ld hl,ATTR+23*32+18
        ld b,6
.at:    ld (hl),e
        inc hl
        djnz .at
        ld a,185
.ln:    push af
        push bc
        call yaddr
        pop bc
        ld a,l
        add a,18
        ld l,a
        ld d,c
        ld b,6
.cell:  ld a,d
        sub 8
        jr c,.part
        ld d,a
        ld (hl),0xFF
        jr .nx
.part:  ld a,d
        ld d,0
        push hl
        ld hl,hbits
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        pop hl
        ld (hl),a
.nx:    inc l
        djnz .cell
        pop af
        inc a
        cp 191
        jr nz,.ln
        ret
hbits:  db 0,0x80,0xC0,0xE0,0xF0,0xF8,0xFC,0xFE

; ---- the balloon ---------------------------------------------------------------
; on entering a room: maybe send a balloon across
fl_spawn:
        xor a
        ld (fl_on),a
        ld (fl_mode),a
        ld a,(room)
        cp R_HALL
        jr nz,.bal
        ld a,F_SUDS
        call test_flag
        jr nz,.bal
        ld a,1
        ld (fl_mode),a          ; Suds blows bubbles here instead
        ld a,0xC0
        ld (fl_t),a
        ret
.bal:   ld a,(room)
        ld c,a
        srl a
        srl a
        srl a
        ld hl,fl_rooms
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,c
        and 7
        ld b,a
        ld a,(hl)
        inc b
.bit:   rrca
        djnz .bit
        ret nc                  ; no balloons in this room
        call rnd8
        ld b,a
        ld a,(health)
        cp 30
        jr c,.go                ; hungry: always one
        ld a,b
        and 3
        ret z
.go:    ld a,b
        and 7
        ld hl,bal_inks
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ld (fl_ink),a
        ld a,b
        rla
        ld a,4
        ld c,4
        jr nc,.lr
        ld a,224
        ld c,-4
.lr:    ld (fl_x),a
        ld a,c
        ld (fl_dx),a
        call in_castle
        ld a,0
        ld c,2                  ; in the castle it bobs just below the ceiling
        jr nz,.y
        ld a,b
        and 0x1E
        add a,4                 ; 4..34
        ld c,2                  ; and it drifts up and down
.y:     ld (fl_y),a
        ld a,c
        ld (fl_dy),a
        ld hl,ATTR              ; not a colour used as paper in the sky band
        ld c,0                  ; (papers seen, one bit each)
        ld b,64
.pm:    ld a,(hl)
        rrca
        rrca
        rrca
        and 7
        call fl_bit
        or c
        ld c,a
        ld a,l
        add a,4
        ld l,a
        jr nc,$+3
        inc h
        djnz .pm
        ld a,(fl_ink)
        ld e,7
.pk:    push af
        call fl_bit
        and c
        jr z,.got
        pop af
        inc a
        cp 8
        jr c,$+4
        ld a,1
        dec e
        jr nz,.pk
        jr .inkok
.got:   pop af
        ld (fl_ink),a
.inkok:
        ld a,1
        ld (fl_on),a
        ld (fl_t),a
        ret

; A = 0..7 -> A = 1 << A (keeps HL)
fl_bit: push hl
        ld hl,.bits
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        pop hl
        ret
.bits:  db 1,2,4,8,16,32,64,128

; after the interrupt: every 4th frame move the balloon
fl_frame:
        ld hl,fl_t
        ld a,(fl_on)
        or a
        jr nz,.on
        ld a,(fl_mode)
        or a
        ret z
        inc (hl)                ; a new bubble now and then
        ret nz
        ld a,SUDS_X-8
        ld (fl_x),a
        ld a,40
        ld (fl_y),a
        ld a,-4
        ld (fl_dx),a
        ld a,0x0F
        ld (fl_ink),a
        ld a,1
        ld (fl_on),a
        ld (hl),a
        ret
.on:    inc (hl)
        ld a,(hl)
        and 3
        ret nz
        call fl_hide
        ld a,(fl_mode)
        or a
        jr z,.float
        ld a,(fl_t)             ; bubbles rise
        and 31
        jr nz,.side
        ld a,(fl_y)
        sub 8
        jr nc,.up
        xor a                   ; gone: next one soon
        ld (fl_on),a
        ld a,0xA0
        ld (fl_t),a
        ret
.up:    ld (fl_y),a
        jr .side
.float: ld a,(fl_dy)            ; balloons bob about: outdoors y 12..40 (down to
        or a                    ; Wormwood's head), in the castle 0..16
        jr z,.side
        ld b,a
        push bc
        call rnd8
        pop bc
        and 15
        jr nz,.nf
        ld a,b                  ; now and then the wind changes
        neg
        ld b,a
.nf:    call in_castle
        ld de,41*256+12
        jr z,$+5
        ld de,17*256+0
        ld a,(fl_y)
        add a,b
        cp e
        jr c,.flip
        cp d
        jr c,.yok
.flip:  ld a,b
        neg
        ld b,a
        ld a,(fl_y)
.yok:   ld (fl_y),a
        ld a,b
        ld (fl_dy),a
.side:  ld a,(fl_dx)
        ld b,a
        ld a,(fl_x)
        add a,b
        cp 225
        jr c,.ok
        ld a,b                  ; bounce off the sides
        neg
        ld (fl_dx),a
        ld a,(fl_x)
.ok:    ld (fl_x),a
; save what's under it, colour it and draw it
fl_show:
        ld a,(fl_x)
        ld (fl_ox),a
        ld (spr_x),a
        ld a,(fl_y)
        ld (fl_oy),a
        ld (spr_y),a
        ld de,fl_buf
        ld b,FL_H
.l:     push af
        push bc
        push de
        call fl_addr
        pop de
        ldi
        ldi
        ldi
        pop bc
        pop af
        inc a
        djnz .l
        call fl_aaddr
        ld de,fl_buf+72
        ld a,(fl_ink)
        ld c,a
        call fl_rows
.ar:    push bc
        push hl
        ld b,3
.ac:    ld a,(hl)
        ld (de),a
        inc de
        ld a,(hl)
        rrca
        rrca
        rrca
        xor c
        and 7
        ld a,c
        jr nz,.ik
        xor 7                   ; same as the paper here: the opposite colour
.ik:    ld (.ci+1),a
        ld a,(hl)
        and 0xF8
.ci:    or 0
        ld (hl),a
        inc hl
        djnz .ac
        pop hl
        ld bc,32
        add hl,bc
        pop bc
        djnz .ar
        ld a,FL_H
        ld (spr_h),a
        ld a,2
        ld (spr_w),a
        xor a
        ld (spr_flip),a
        ld ix,spr_pieball
        ld a,(fl_mode)
        or a
        jr z,$+6
        ld ix,spr_bubble
        call draw_sprite
        ld a,2
        ld (fl_on),a
        ret

; put the background back
fl_hide:
        ld a,(fl_on)
        cp 2
        ret nz
        dec a
        ld (fl_on),a
        ld a,(fl_oy)
        ld hl,fl_buf
        ld b,FL_H
.l:     push af
        push bc
        push hl
        call fl_addr
        ex de,hl
        pop hl
        ldi
        ldi
        ldi
        pop bc
        pop af
        inc a
        djnz .l
        call fl_aaddr
        ex de,hl
        ld hl,fl_buf+72
        call fl_rows
.ar:    push bc
        ld bc,3
        ldir
        ex de,hl
        ld bc,29
        add hl,bc
        ex de,hl
        pop bc
        djnz .ar
        ret

; B = character rows the balloon covers (3, or 4 when it isn't on a row boundary)
fl_rows:
        ld a,(fl_oy)
        and 7
        ld b,3
        ret z
        inc b
        ret

; A = line -> HL = screen address at the balloon's column
fl_addr:
        call yaddr
        ld a,(fl_ox)
        rrca
        rrca
        rrca
        and 31
        add a,l
        ld l,a
        ret
; HL = attribute address of the balloon's top-left cell
fl_aaddr:
        ld a,(fl_oy)
        and 0xF8
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld a,(fl_ox)
        rrca
        rrca
        rrca
        and 31
        add a,l
        ld l,a
        ld de,ATTR
        add hl,de
        ret

; every frame: Wormwood touching the balloon catches it
fl_touch:
        ld a,(fl_on)
        cp 2
        ret nz
        ld a,(fl_mode)
        or a
        ret nz                  ; Suds's bubbles are still popped with FIRE
        ld a,(fl_y)
        add a,FL_H+8            ; the balloon's bottom, plus a bit of reach
        ld b,a
        ld a,(prow)
        add a,a
        add a,a
        add a,a                 ; Wormwood's top line
        cp b
        ret nc
        ld a,(fl_x)
        add a,8
        ld b,a
        call pcentre
        sub b
        jr nc,$+4
        neg
        cp 14
        ret nc
        ld a,(wvis)
        push af
        call whide
        call fl_try
        pop af
        or a
        ret z
        jp wshow

; FIRE: is Wormwood under the balloon? NZ = popped it
fl_try:
        ld a,(fl_on)
        or a
        ret z
        ld a,(fl_x)
        add a,8
        ld b,a
        call pcentre
        sub b
        jr nc,$+4
        neg
        cp 16
        jr c,.pop
        xor a
        ret
.pop:   call fl_hide
        xor a
        ld (fl_on),a
        call pop_snd
        ld a,(fl_mode)
        or a
        jr nz,.bub
        ld a,20
        call add_health
        ld hl,msg_pie
        call show_msg
        or 1
        ret

; a bubble for Suds
.bub:   ld a,0xC0
        ld (fl_t),a
        ld hl,fl_cnt
        inc (hl)
        ld a,(hl)
        cp 5
        jr z,.five
        add a,a
        ld hl,bub_msgs-2
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call show_msg
        or 1
        ret
.five:  xor a
        ld (fl_mode),a
        ld a,F_SUDS
        call set_flag
        ld hl,coins
        inc (hl)
        ld a,HMAX
        ld (health),a
        ld hl,bub5
        call say
        call draw_status
        ld hl,jingle_win
        call tune
        or 1
        ret
bub_msgs: dw bub1, bub2, bub3, bub4

; Suds: FIRE when not under a bubble
n_suds: ld a,F_SUDS
        call test_flag
        ld hl,sudsa
        jp nz,show_msg
        ld hl,sudsh
        jp show_msg

fl_buf: ds 84                   ; 24 lines x 3 bytes, then up to 4 x 3 attributes
