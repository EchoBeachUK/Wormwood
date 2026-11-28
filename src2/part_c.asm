; =============================================================================
;  Text
; =============================================================================
; print string HL at row B col C with attribute A ; 13 = newline, 0 = end
print_at:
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
        call print_char
        pop hl
        jr .next

; packed text: the next character from HL (expanding dictionary words)
txt_start:
        push hl
        ld hl,0
        ld (tokp),hl
        pop hl
        ret
txt_get:
        push de
        ld de,(tokp)
        ld a,d
        or e
        jr z,.main
        ld a,(de)
        inc de
        ld (tokp),de
        or a
        jr nz,.ret
        ld (tokp),a             ; end of the word: back to the text
        ld (tokp+1),a
.main:  ld a,(hl)
        inc hl
        cp 128
        jr c,.ret
        push hl
        sub 128
        ld l,a
        ld h,0
        add hl,hl
        ld de,tok_table
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        ld a,(de)
        inc de
        ld (tokp),de
.ret:   pop de
        ret
tokp:   dw 0

; A = character at prt_row/prt_col, advances column
print_char:
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,0x3D00-256
        add hl,de               ; font data
        push hl
        ld a,(prt_row)
        add a,a
        add a,a
        add a,a
        call yaddr
        ld a,(prt_col)
        add a,l
        ld l,a
        pop de
        ld b,8
.l:     ld a,(de)
        ld c,a
        srl a
        or c                    ; bold
        ld (hl),a
        inc h
        inc de
        djnz .l
        ; attribute
        ld a,(prt_row)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(prt_col)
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

; print HL centred on row B with attr A (single line)
print_centre:
        push af
        push hl
        ld c,0
        call txt_start
.len:   call txt_get
        or a
        jr z,.got
        inc c
        jr .len
.got:   ld a,32
        sub c
        srl a
        ld c,a
        pop hl
        pop af
        jp print_at

; clear text rows B..B+C-1 (bitmap) and set their attrs to A
clear_rows:
        ld (.at+1),a
        push bc
.r:     push bc
        ld a,b
        add a,a
        add a,a
        add a,a
        ld c,8
.l:     push af
        push bc
        call yaddr
        ld d,h
        ld e,l
        inc de
        ld (hl),0
        ld bc,31
        ldir
        pop bc
        pop af
        inc a
        dec c
        jr nz,.l
        pop bc
        inc b
        dec c
        jr nz,.r
        pop bc
.ar:    push bc
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,ATTR
        add hl,de
.at:    ld a,0
        ld b,32
.al:    ld (hl),a
        inc hl
        djnz .al
        pop bc
        inc b
        dec c
        jr nz,.ar
        ret
