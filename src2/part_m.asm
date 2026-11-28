; =============================================================================
;  Fruit machines   (A = 1 laundrette WASH 'N' WIN, 2 reactor control)
; =============================================================================
machine:
        ld sp,STACKTOP
        ld (mtype),a
        xor a
        ld (mstate),a
        ld a,P_CAB
        call show_pic_panel
        ld hl,s_wash
        ld a,(mtype)
        cp 1
        jr z,$+5
        ld hl,s_react
        ld b,2
        ld a,0x5E               ; bright magenta paper yellow ink
        call print_centre
        ld hl,s_pay
        ld b,14
        ld a,0x5F
        call print_centre
        ld hl,s_wash
        ld a,(mtype)
        cp 1
        jr z,$+5
        ld hl,s_react
        call panel_title
        ; random start positions
        ld a,(frames)
        ld b,a
        ld a,r
        xor b
        ld hl,ridx
        ld b,3
.rs:    ld c,a
        and 7
        ld (hl),a
        inc hl
        ld a,c
        rrca
        rrca
        rrca
        add a,5
        djnz .rs
        xor a
        ld (rpix),a
        ld (rpix+1),a
        ld (rpix+2),a
        ld (rspin),a
        ld (rspin+1),a
        ld (rspin+2),a
        call draw_reels
        call colour_reels
        call draw_status
        ld hl,0
        ld (lastmsg),hl
        ld hl,msg_m1
        ld a,(mtype)
        cp 1
        jr z,$+5
        ld hl,msg_m2
        call force_msg

mloop:  halt
        call poll
        call chase_lights
        ld a,(mstate)
        or a
        jr nz,.spinning
        ; idle
        ld a,(press)
        bit 3,a
        jp nz,leave_machine
        bit 4,a
        jr z,mloop
        ; start a spin
        ld a,(mtype)
        cp 1
        jr nz,.free
        ld a,(coins)
        or a
        jr nz,.pay
        ld a,1
        ld (coins),a
        call draw_status
        ld hl,msg_kick
.say:   call force_msg
        jr mloop
.pay:   dec a
        ld (coins),a
        call draw_status
.free:  ld a,1
        ld (mstate),a
        ld (rspin),a
        ld (rspin+1),a
        ld (rspin+2),a
        xor a
        ld (rstop),a
        ld (rstop+1),a
        ld (rstop+2),a
        ld (mnext),a
        ld (mtimer),a
        call colour_reels
        ld hl,msg_none
        ld a,(rig)
        or a
        jr z,$+5
        ld hl,msg_pity
        call force_msg
        jr mloop

.spinning:
        ; fire stops the next reel
        ld a,(press)
        bit 4,a
        jr z,.nofire
        ld a,(mnext)
        cp 3
        jr nc,.nofire
        ld hl,rstop
        add a,l
        ld l,a
        ld (hl),1
        ld hl,mnext
        inc (hl)
.nofire:
        ; automatic stops
        ld hl,mtimer
        inc (hl)
        ld a,(hl)
        cp 50
        jr nz,$+7
        ld a,1
        ld (rstop),a
        ld a,(hl)
        cp 75
        jr nz,$+7
        ld a,1
        ld (rstop+1),a
        ld a,(hl)
        cp 100
        jr nz,$+7
        ld a,1
        ld (rstop+2),a
        ; advance reels
        ld c,0
.adv:   ld hl,rspin
        ld a,c
        add a,l
        ld l,a
        ld a,(hl)
        or a
        jr z,.nextreel
        ; stopping?
        ld hl,rstop
        ld a,c
        add a,l
        ld l,a
        ld a,(hl)
        or a
        jr z,.move
        ld hl,rpix
        ld a,c
        add a,l
        ld l,a
        ld a,(hl)
        or a
        jr nz,.move
        ; aligned: if rigged, only stop on a WORM
        ld a,(rig)
        or a
        jr z,.halt
        push bc
        call mid_symbol
        pop bc
        cp 4
        jr nz,.move
.halt:  ld hl,rspin
        ld a,c
        add a,l
        ld l,a
        ld (hl),0
        push bc
        call click
        pop bc
        jr .nextreel
.move:  ld hl,rpix
        ld a,c
        add a,l
        ld l,a
        ld a,(hl)
        sub 6                   ; the reels roll downwards
        jr nc,.nowrap
        add a,24
        ld (hl),a
        ld hl,ridx
        ld a,c
        add a,l
        ld l,a
        ld a,(hl)
        dec a
        jp p,$+5
        ld a,11
        ld (hl),a
        jr .nextreel
.nowrap:
        ld (hl),a
.nextreel:
        inc c
        ld a,c
        cp 3
        jr nz,.adv
        call draw_reels
        ld a,(rspin)
        ld b,a
        ld a,(rspin+1)
        or b
        ld b,a
        ld a,(rspin+2)
        or b
        jp nz,mloop
        ; all stopped
        xor a
        ld (mstate),a
        call colour_reels
        call evaluate
        jp mloop

; C = reel -> A = symbol on the win line (assumes aligned)
mid_symbol:
        ld hl,ridx
        ld a,c
        add a,l
        ld l,a
        ld a,(hl)
        inc a
        cp 12
        jr c,$+3
        xor a
        ld e,a
        ld a,c
        add a,a
        add a,a
        ld b,a
        add a,a
        add a,b                 ; c*12
        add a,e
        ld hl,strips
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ret

evaluate:
        ld c,0
        call mid_symbol
        ld d,a
        push de
        ld c,1
        call mid_symbol
        pop de
        ld e,a
        push de
        ld c,2
        call mid_symbol
        pop de
        ld c,a
        ; d,e,c = three symbols
        ld a,d
        cp e
        jr nz,.lose
        cp c
        jr nz,.lose
        ; three in a row!
        xor a
        ld (losses),a
        ld (rig),a
        ld a,(mtype)
        cp 2
        jp z,reactor_won
        ld a,(coins)
        add a,5
        cp 100
        jr c,$+4
        ld a,99
        ld (coins),a
        call draw_status
        ld hl,msg_jackpot
        call force_msg
        ld hl,jingle_win
        jp tune
.lose:  ; count cherries (symbol 0)
        ld b,0
        ld a,d
        or a
        jr nz,$+3
        inc b
        ld a,e
        or a
        jr nz,$+3
        inc b
        ld a,c
        or a
        jr nz,$+3
        inc b
        ld hl,losses
        inc (hl)
        ld a,(mtype)
        cp 2
        jr z,.rlose
        ld a,(hl)
        cp 4
        jr c,$+7
        ld a,1
        ld (rig),a
        ld a,b
        cp 2
        jr c,.nothing
        ld hl,coins
        inc (hl)
        call draw_status
        ld hl,msg_pair
        call force_msg
        ld hl,jingle_got
        jp tune
.nothing:
        ld a,(frames)
        and 3
        ld hl,msg_lose0
        jr z,.sl
        ld hl,msg_lose1
        dec a
        jr z,.sl
        ld hl,msg_lose2
.sl:    call force_msg
        ld hl,jingle_sad
        jp tune
.rlose: ld a,(hl)
        cp 3
        jr c,$+7
        ld a,1
        ld (rig),a
        ld hl,msg_rlose
        call force_msg
        ld hl,jingle_sad
        jp tune

leave_machine:
        call blip
        call enter_room
        jp main_loop

; draw the three reels into their windows (rows 4..12)
draw_reels:
        xor a
        ld (.reel),a
.r:     ld a,(.reel)
        ld c,a
        add a,a
        add a,a
        add a,a
        sub c                   ; c*7
        add a,7
        ld (.col+1),a
        ld a,c
        add a,a
        add a,a
        ld b,a
        add a,a
        add a,b                 ; c*12
        ld hl,strips
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld (.sb),hl
        ld hl,ridx
        ld a,c
        add a,l
        ld l,a
        ld a,(hl)
        ld (.s),a
        ld hl,rpix
        ld a,c
        add a,l
        ld l,a
        ld c,(hl)               ; pixel row within symbol
        ld ix,LINETAB+64        ; y = 32
        ld b,72
.seg:   call .src
.ln:    ld a,(ix+0)
.col:   add a,0
        ld e,a
        ld d,(ix+1)
        inc ix
        inc ix
        ld a,(hl)
        ld (de),a
        inc hl
        inc e
        ld a,(hl)
        ld (de),a
        inc hl
        inc e
        ld a,(hl)
        ld (de),a
        inc hl
        inc c
        ld a,c
        cp 24
        jr nz,.same
        ld c,0
        ld a,(.s)
        inc a
        cp 12
        jr c,$+3
        xor a
        ld (.s),a
        dec b
        jr nz,.seg
        jr .done
.same:  djnz .ln
.done:  ld a,(.reel)
        inc a
        ld (.reel),a
        cp 3
        jr nz,.r
        ret
; HL = symbols + strip[s]*72 + c*3
.src:   ld hl,(.sb)
        ld a,(.s)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de               ; *72
        ld a,c
        add a,a
        add a,c
        ld e,a
        ld d,0
        add hl,de
        ld de,symbols
        add hl,de
        ret
.reel:  db 0
.s:     db 0
.sb:    dw 0

; colour reels: white while spinning, symbol colours when stopped
colour_reels:
        ld c,0
.r:     push bc
        ld a,c
        add a,a
        add a,a
        add a,a
        sub c
        add a,7
        ld (.cl+1),a
        ld hl,rspin
        ld a,c
        add a,l
        ld l,a
        ld a,(hl)
        or a
        jr z,.stopped
        ld b,4
        ld de,0x0903
        ld a,7
.cl:    ld c,0
        call ink_block
        jr .nx
.stopped:
        ; three visible symbols: ridx, ridx+1, ridx+2
        ld hl,ridx
        ld a,c
        add a,l
        ld l,a
        ld e,(hl)
        ld b,4                  ; row
        ld d,3
.sy:    push bc
        push de
        ; symbol id at strip[c*12 + e]
        ld a,c
        add a,a
        add a,a
        ld h,a
        add a,a
        add a,h
        add a,e
        ld hl,strips
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ld hl,symcol
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        push af
        ld a,(.cl+1)
        ld c,a
        pop af
        ld de,0x0303
        call ink_block
        pop de
        pop bc
        inc e
        ld a,e
        cp 12
        jr c,$+4
        ld e,0
        ld a,b
        add a,3
        ld b,a
        dec d
        jr nz,.sy
.nx:    pop bc
        inc c
        ld a,c
        cp 3
        jr nz,.r
        ret

symcol: db 2,6,5,7,4,3          ; cherry lemon bell bar worm seven

strips:
        db 0,1,2,3,0,4,1,5,0,2,1,3
        db 1,0,3,2,5,0,1,4,2,0,3,1
        db 2,0,1,5,3,0,4,1,0,2,3,1

; flash the bulbs in rows 0 and 17
chase_lights:
        ld a,(frames)
        and 7
        ret nz
        ld hl,lights
        ld a,(hl)
        xor 1
        ld (hl),a
        ld hl,ATTR+4
        call .row
        ld hl,ATTR+16*32+4
        ; fall through
.row:   ld b,12
.l:     ld a,(lights)
        or a
        ld a,0x5E
        jr z,$+4
        ld a,0x5A
        ld (hl),a
        inc hl
        ld a,(lights)
        or a
        ld a,0x5A
        jr z,$+4
        ld a,0x5E
        ld (hl),a
        inc hl
        djnz .l
        ret
