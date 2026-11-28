; =============================================================================
;  Sweets (round 4b): foil-wrapped sweets in four colours and a green hexagon
;  lie at the front of the floor (character row 16) in many rooms. Walk over
;  one to eat it: energy up. Each room's sweet can only be eaten once.
; =============================================================================
SW_Y     equ 128

; HL = this room's entry in sweet_tab (room, column, type); Z if none or eaten
sw_find:
        ld a,(room)
        ld c,a
        ld hl,sweet_tab
.l:     ld a,(hl)
        cp 255
        ret z
        cp c
        jr z,.got
        inc hl
        inc hl
        inc hl
        jr .l
.got:   push hl
        ld hl,swtaken
        ld b,0
        add hl,bc
        ld a,(hl)
        pop hl
        cpl                     ; 0 eaten -> FF (NZ) .. so flip back
        and 1                   ; NZ = still there
        ret

sw_draw:
        xor a
        ld (sw_on),a
        call sw_find
        ret z
        inc hl
        ld a,(hl)               ; column
        add a,a
        add a,a
        add a,a
        ld (sw_x),a
        inc hl
        ld c,(hl)               ; type 0..4
        ld a,(sw_x)
        rrca
        rrca
        rrca
        ld hl,ATTR+16*32
        add a,l
        ld l,a
        ld a,(hl)
        rrca
        rrca
        rrca
        and 7
        ld b,a                  ; floor paper
.ty:    ld a,c
        ld de,sw_inks
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld a,(de)
        cp b
        jr nz,.ok
        ld a,c                  ; same as the floor: try the next sweet
        inc a
        cp 5
        jr c,$+3
        xor a
        ld c,a
        jr .ty
.ok:    ld e,a                  ; ink
        ; save the cells
        push hl
        push bc
        push de
        ld de,sw_buf
        ld a,SW_Y
.sv:    push af
        push de
        call sw_addr
        pop de
        ldi
        ldi
        ldi
        pop af
        inc a
        cp SW_Y+8
        jr nz,.sv
        pop de
        pop bc
        pop hl
        ld a,(hl)
        ld (sw_buf+24),a
        inc hl
        ld a,(hl)
        ld (sw_buf+25),a
        dec hl
        ld a,(hl)
        and 0x38
        or 0x40
        or e
        ld (hl),a
        inc hl
        ld (hl),a
        ld a,(sw_x)
        ld (spr_x),a
        ld a,SW_Y
        ld (spr_y),a
        ld a,8
        ld (spr_h),a
        ld a,2
        ld (spr_w),a
        xor a
        ld (spr_flip),a
        ld ix,spr_foil
        ld a,c
        cp 4
        jr nz,$+6
        ld ix,spr_hex
        call draw_sprite
        ld a,1
        ld (sw_on),a
        ret

; A = line -> HL = screen address at the sweet's column
sw_addr:
        call yaddr
        ld a,(sw_x)
        rrca
        rrca
        rrca
        add a,l
        ld l,a
        ret

; walk over it (at the front of the room) to eat it
sw_tick:
        ld a,(sw_on)
        or a
        ret z
        ld a,(prow)
        cp 8
        ret c
        ld a,(sw_x)
        add a,8
        ld b,a
        call pcentre
        sub b
        jr nc,$+4
        neg
        cp 10
        ret nc
        xor a
        ld (sw_on),a
        ld hl,sw_buf
        ld a,SW_Y
.rs:    push af
        push hl
        call sw_addr
        ex de,hl
        pop hl
        ldi
        ldi
        ldi
        pop af
        inc a
        cp SW_Y+8
        jr nz,.rs
        ld a,(sw_x)
        rrca
        rrca
        rrca
        ld de,ATTR+16*32
        add a,e
        ld e,a
        ldi
        ldi
        ld a,(room)
        ld e,a
        ld d,0
        ld hl,swtaken
        add hl,de
        ld (hl),1
        call blip
        ld a,10
        call add_health
        ld hl,msg_sweet
        jp show_msg

sw_inks: db 2,1,3,6,4           ; red, blue, magenta, gold foil; green hexagon
sw_buf:  ds 26
