; =============================================================================
;  "This is Wormwood": the pendulum figure bursts balloons with his arms.
;  Bank 7 stays paged in the whole time and the two screens take turns: each
;  update is drawn into the hidden screen, which is then shown. So all code
;  and data used here lives below 0xC000.
; =============================================================================
BG_TOP   equ 56                 ; play area: lines 56..127, columns 2..29
NBAL     equ 4
BALSIZE  equ 6                  ; state (0 none, 1 floating, 2+ popping), x, y, ink, dx, timer
FX_MIN   equ 32
FX_MAX   equ 172

balloon_game:
        ld hl,s_bhelp
        ld b,6
        ld a,0x38
        call print64_centre
        ld hl,s_popped
        ld bc,0x0032
        ld a,0x38
        call print64_at
        xor a
        ld (bg_score),a
        ld (bg_k),a
        ld (bg_spin),a
        ld (bg_al),a
        ld (bg_ar),a
        ld hl,0
        ld (bg_time),hl
        ld a,104
        ld (bg_fx),a
        ld hl,bg_bal
        ld b,NBAL*BALSIZE
.cl:    ld (hl),0
        inc hl
        djnz .cl
        call wait_release
        di
        ld a,7
        call setbank
        ld hl,0x4000
        ld de,0xC000
        ld bc,6912
        ldir
        ei
        ld a,0x80
        ld (bg_toff),a          ; draw into the shadow screen first
.loop:  call bg_draw
        halt
        ld a,(bg_toff)
        or a
        ld a,0
        jr z,$+4
        ld a,8
        ld (scrbit),a
        ld a,7
        call setbank            ; show what was just drawn
        ld a,(bg_toff)
        xor 0x80
        ld (bg_toff),a
        call bg_update
        ld a,0xBF               ; ENTER: carry on
        in a,(254)
        rra
        jr nc,.done
        ld hl,(bg_time)
        inc hl
        ld (bg_time),hl
        ld a,h
        cp 6                    ; about a minute
        jr nz,.loop
.done:  call blip
        call wait_release
        xor a
        ld (scrbit),a
        jp setbank              ; bank 0, normal screen

; ---- game logic ------------------------------------------------------------------
bg_update:
        call read_input
        ld c,a
        ld a,(bg_fx)
        bit 0,c
        jr z,.nr
        cp FX_MAX
        jr nc,.nr
        add a,4
.nr:    bit 1,c
        jr z,.nl
        cp FX_MIN+1
        jr c,.nl
        sub 4
.nl:    ld (bg_fx),a
        ; the arms
        ld a,(bg_spin)
        or a
        jr nz,.spin
        bit 4,c
        jr z,.pend
        ld a,16
        ld (bg_spin),a
        xor a
        ld (bg_spa),a
        ld de,0x2008
        call beep
.spin:  ld hl,bg_spin
        dec (hl)
        ld a,(bg_spa)
        add a,4
        and 63
        ld (bg_spa),a
        ld (bg_ar),a            ; right arm goes round one way...
        neg
        and 63
        ld (bg_al),a            ; ...and the left arm the other
        jr .balls
.pend:  ld hl,bg_k              ; swinging gently like a pendulum
        inc (hl)
        ld a,(hl)
        rra
        and 15
        ld e,a
        ld d,0
        ld hl,swing
        add hl,de
        ld a,(hl)
        ld (bg_al),a
        ld (bg_ar),a
        ld a,(bg_k)
        and 15
        cp 8
        call z,click
        ; ---- balloons ----
.balls: ld ix,bg_bal
        ld b,NBAL
.bl:    push bc
        ld a,(ix+0)
        or a
        jr nz,.live
        call rnd8               ; a new one now and then
        cp 7
        jp nc,.next
        call rnd8
        and 0xFC
        cp 205
        jp nc,.next
        add a,16
        ld (ix+1),a
        ld (ix+2),112
        call rnd8
        and 7
        ld e,a
        ld d,0
        ld hl,bal_inks
        add hl,de
        ld a,(hl)
        ld (ix+3),a
        call rnd8
        and 1
        ld a,4
        jr z,$+4
        ld a,252
        ld (ix+4),a
        ld (ix+5),0
        ld (ix+0),1
        jr .next
.live:  cp 1
        jr nz,.popping
        dec (ix+2)              ; float up
        ld a,(ix+2)
        cp BG_TOP
        jr nc,.drift
        ld (ix+0),0             ; it got away
        jr .next
.drift: inc (ix+5)
        ld a,(ix+5)
        and 7
        jr nz,.hit
        ld a,(ix+1)
        add a,(ix+4)
        cp 16
        jr c,.bounce
        cp 221
        jr nc,.bounce
        ld (ix+1),a
        jr .hit
.bounce:
        ld a,(ix+4)
        neg
        ld (ix+4),a
.hit:   ld a,(bg_spin)          ; only spinning arms burst them
        or a
        jp z,.next
        ld hl,bg_hands
        call .near
        jr z,.pop
        ld hl,bg_hands+2
        call .near
        jr nz,.next
.pop:   ld (ix+0),8
        ld a,(bg_score)
        cp 99
        jr nc,$+6
        inc a
        ld (bg_score),a
        call pop_snd
        jr .next
.popping:
        dec (ix+0)
        ld a,(ix+0)
        cp 1
        jr nz,.next
        ld (ix+0),0
.next:  ld de,BALSIZE
        add ix,de
        pop bc
        dec b
        jp nz,.bl
        ret
; HL -> hand (x, y): Z if it is touching balloon IX
.near:  ld a,(ix+1)
        add a,6
        sub (hl)
        jr nc,$+4
        neg
        cp 10
        jr nc,.no
        inc hl
        ld a,(ix+2)
        add a,6
        sub (hl)
        jr nc,$+4
        neg
        cp 10
        jr nc,.no
        xor a
        ret
.no:    or 1
        ret

bal_inks: db 2,3,4,5,6,1,2,4

; A = random byte
rnd8:   push bc
        ld a,(rndseed)
        ld b,a
        add a,a
        add a,a
        add a,b
        inc a
        ld (rndseed),a
        ld b,a
        ld a,r
        xor b
        pop bc
        ret

pop_snd:
        ld b,60
.l:     ld a,r
        and 0x10
        out (254),a
        ld a,b
.d:     dec a
        jr nz,.d
        djnz .l
        ret

; ---- drawing (into the hidden screen) ------------------------------------------------
; A = line -> HL = its address on the screen being drawn (trashes DE)
bg_line:
        ld l,a
        ld h,0
        add hl,hl
        ld de,LINETAB
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(bg_toff)
        add a,h
        ld h,a
        ret

bg_draw:
        ; clear the play area
        ld b,BG_TOP
.cl:    ld a,b
        call bg_line
        inc l
        inc l
        xor a
        DUP 28
        ld (hl),a
        inc l
        EDUP
        inc b
        ld a,b
        cp 128
        jr nz,.cl
        ld a,(bg_toff)
        add a,0x58
        ld h,a
        ld l,7*32+2
        ld c,9
.ca:    ld b,28
.cb:    ld (hl),0x38
        inc hl
        djnz .cb
        ld de,4
        add hl,de
        dec c
        jr nz,.ca
        ; balloons
        ld ix,bg_bal
        ld b,NBAL
.db:    push bc
        ld a,(ix+0)
        or a
        call nz,bg_balloon
        ld de,BALSIZE
        add ix,de
        pop bc
        djnz .db
        ; the figure
        ld a,(bg_fx)
        and 4
        ld hl,fig_spr0
        jr z,$+5
        ld hl,fig_spr4
        ex de,hl
        ld a,(bg_fx)
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld a,BG_TOP
        ld b,72
.fl:    push bc
        push af
        push de
        call bg_line
        pop de
        ld a,l
        add a,c
        ld l,a
        DUP 7
        ld a,(de)
        or (hl)
        ld (hl),a
        inc de
        inc l
        EDUP
        pop af
        inc a
        pop bc
        djnz .fl
        ; the arms
        ld a,(bg_fx)
        add a,6
        ld (bg_px),a
        ld a,(bg_al)
        ld hl,bg_hands
        call bg_arm
        ld a,(bg_fx)
        add a,42
        ld (bg_px),a
        ld a,(bg_ar)
        ld hl,bg_hands+2
        call bg_arm
        ; the score (ROM font digits at row 0, columns 29-30)
        ld a,(bg_score)
        ld b,'0'-1
.tens:  inc b
        sub 10
        jr nc,.tens
        add a,10+'0'
        push af
        ld a,b
        ld c,29
        call bg_char
        pop af
        ld c,30
; A = character, C = column: ROM font to row 0 of the drawing screen
bg_char:
        sub 32
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,0x3D00
        add hl,de
        ld a,(bg_toff)
        add a,0x40
        ld d,a
        ld e,c
        ld b,8
.c:     ld a,(hl)
        ld (de),a
        inc hl
        inc d
        djnz .c
        ret

; balloon IX (A = state)
bg_balloon:
        cp 1
        ld hl,bal_spr0
        jr z,$+5
        ld hl,pop_spr0
        ld a,(ix+1)
        and 4
        jr z,.s0
        ld de,48
        add hl,de
.s0:    ex de,hl
        ld a,(ix+1)
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld a,(ix+2)
        ld b,16
.ln:    push bc
        push af
        push de
        call bg_line
        pop de
        ld a,l
        add a,c
        ld l,a
        DUP 3
        ld a,(de)
        or (hl)
        ld (hl),a
        inc de
        inc l
        EDUP
        pop af
        inc a
        pop bc
        djnz .ln
        ; colour its cells
        ld a,(ix+2)
        rrca
        rrca
        rrca
        and 31
        ld b,a                  ; first row
        ld a,(ix+2)
        add a,15
        rrca
        rrca
        rrca
        and 31
        sub b
        inc a
        ld e,a                  ; number of rows
        ld a,b
        call rowattr            ; HL = attr row (normal screen)
        ld a,(bg_toff)
        add a,h
        ld h,a
        ld a,l
        add a,c
        ld l,a
        ld a,(ix+3)
        or 0x38
        ld b,e
.at:    ld (hl),a
        inc l
        ld (hl),a
        ld de,31
        add hl,de
        djnz .at
        ret

; A = angle (0 down, 16 right, 32 up, 48 left), pivot x (bg_px), y 76;
; HL = where to keep the hand's centre
bg_arm:
        ld (bg_hp),hl
        add a,a
        push af
        ld e,a
        ld d,0
        ld hl,sinw
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (bg_dx),de
        pop af
        add a,32
        and 127
        ld e,a
        ld d,0
        ld hl,sinw
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (bg_dy),de
        ld a,(bg_px)
        ld h,a
        ld l,128
        ld (bg_ax),hl
        ld h,76
        ld (bg_ay),hl
        ld b,15
.st:    push bc
        call .step
        call bg_blob2
        pop bc
        djnz .st
        ld b,4
.h:     push bc
        call .step
        pop bc
        djnz .h
        ld hl,(bg_hp)
        ld (hl),d
        inc hl
        ld (hl),e
        jp bg_hand
; advance one pixel along the arm -> D = x, E = y
.step:  ld hl,(bg_ax)
        ld de,(bg_dx)
        add hl,de
        ld (bg_ax),hl
        ld b,h
        ld hl,(bg_ay)
        ld de,(bg_dy)
        add hl,de
        ld (bg_ay),hl
        ld d,b
        ld e,h
        ret

; plot a 2x2 block at D = x, E = y (clipped to the play area)
bg_blob2:
        ld a,e
        cp BG_TOP
        ret c
        cp 127
        ret nc
        ld a,d
        cp 16
        ret c
        cp 238
        ret nc
        ld b,2
.r:     push bc
        push de
        ld a,e
        call bg_line
        pop de
        ld a,d
        rrca
        rrca
        rrca
        and 31
        add a,l
        ld l,a
        ld a,d
        and 7
        add a,a
        add a,mask2&255
        ld c,a
        ld a,0
        adc a,mask2/256
        ld b,a
        ld a,(bc)
        or (hl)
        ld (hl),a
        inc bc
        inc l
        ld a,(bc)
        or (hl)
        ld (hl),a
        inc e
        pop bc
        djnz .r
        ret
mask2:  db 0xC0,0, 0x60,0, 0x30,0, 0x18,0, 0x0C,0, 0x06,0, 0x03,0, 0x01,0x80

; a round hand centred on D = x, E = y
bg_hand:
        ld a,d
        sub 3
        cp 16
        ret c
        cp 232
        ret nc
        ld d,a
        ld a,e
        sub 3
        ld e,a
        ld hl,hand_spr
        ld b,7
.r:     push bc
        ld a,e
        cp BG_TOP
        jr c,.skip
        cp 128
        jr nc,.skip
        push hl
        push de
        call bg_line
        pop de
        ld a,d
        rrca
        rrca
        rrca
        and 31
        add a,l
        ld l,a
        ex (sp),hl              ; HL = sprite row, (sp) = screen
        ld b,(hl)
        ld c,0
        ld a,d
        and 7
        jr z,.ns
.sh:    srl b
        rr c
        dec a
        jr nz,.sh
.ns:    ex (sp),hl
        ld a,b
        or (hl)
        ld (hl),a
        inc l
        ld a,c
        or (hl)
        ld (hl),a
        pop hl
.skip:  inc hl
        inc e
        pop bc
        djnz .r
        ret

bg_toff:  db 0
bg_fx:    db 0
bg_score: db 0
bg_k:     db 0
bg_spin:  db 0
bg_spa:   db 0
bg_al:    db 0
bg_ar:    db 0
bg_px:    db 0
bg_time:  dw 0
bg_hp:    dw 0
bg_dx:    dw 0
bg_dy:    dw 0
bg_ax:    dw 0
bg_ay:    dw 0
bg_hands: ds 4
bg_bal:   ds NBAL*BALSIZE

        include "gen/balloon_data.asm"
