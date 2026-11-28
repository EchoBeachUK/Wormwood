; ---- interrupt service routine (reached via JR at 0xFFFF -> 0xFFF4) --------
isr:
        push af
        push hl
        ld hl,(frames)
        inc hl
        ld (frames),hl
        ld a,(musicon)
        or a
        jr z,.nm
        push bc
        push de
        push ix
        ld bc,0x7FFD
        ld a,(curport)
        or 7                    ; bank 7: the music player (screen bit kept)
        out (c),a
        call mus_tick
        ld bc,0x7FFD
        ld a,(curport)          ; back to whatever was paged
        out (c),a
        pop ix
        pop de
        pop bc
.nm:    pop hl
        pop af
        ei
        reti

; ---- tables -------------------------------------------------------------------
init_tables:
        ; screen line address table
        ld ix,LINETAB
        ld b,0                  ; y
.lt:    ld a,b
        and 0xC0
        rrca
        rrca
        rrca
        or 0x40
        ld h,a
        ld a,b
        and 7
        or h
        ld h,a
        ld a,b
        and 0x38
        rlca
        rlca
        ld l,a
        ld (ix+0),l
        ld (ix+1),h
        inc ix
        inc ix
        inc b
        ld a,b
        cp 192
        jr nz,.lt
        ; bit reverse table
        ld hl,FLIPTAB
.ft:    ld a,l
        ld b,8
        ld c,0
.fb:    rra
        rl c
        djnz .fb
        ld (hl),c
        inc l
        jr nz,.ft
        ret

; A = y line -> HL = screen address of column 0 (trashes DE)
yaddr:
        ld l,a
        ld h,0
        add hl,hl
        ld de,LINETAB
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret

; =============================================================================
;  Sprites
; =============================================================================
; IX = sprite data (rows of mask,gfx pairs), spr_x/y/h/w/flip set
draw_sprite:
        ld a,(spr_y)
        ld (cur_y),a
        ld a,(spr_h)
        ld b,a
.row:   push bc
        ld a,(spr_w)
        ld b,a
        ld a,(spr_flip)
        or a
        jr nz,.flipld
        ld hl,rowm
        ld de,rowg
.ld1:   ld a,(ix+0)
        ld (hl),a
        inc hl
        ld a,(ix+1)
        ld (de),a
        inc de
        inc ix
        inc ix
        djnz .ld1
        jr .loaded
.flipld:
        ld a,b
        dec a
        ld e,a
        ld d,0
.ld2:   ld h,FLIPTAB/256
        ld l,(ix+0)
        ld a,(hl)
        ld hl,rowm
        add hl,de
        ld (hl),a
        ld h,FLIPTAB/256
        ld l,(ix+1)
        ld a,(hl)
        ld hl,rowg
        add hl,de
        ld (hl),a
        inc ix
        inc ix
        dec e
        djnz .ld2
.loaded:
        ; extra byte: mask FF, gfx 00
        ld a,(spr_w)
        ld e,a
        ld d,0
        ld hl,rowm
        add hl,de
        ld (hl),0xFF
        ld hl,rowg
        add hl,de
        ld (hl),0
        ; nibble shift?
        ld a,(spr_x)
        and 4
        jr z,.noshift
        ld a,(spr_w)
        inc a
        ld b,a
        ld hl,rowm
        ld a,0x0F
.sm:    rrd
        inc hl
        djnz .sm
        ld a,(spr_w)
        inc a
        ld b,a
        ld hl,rowg
        xor a
.sg:    rrd
        inc hl
        djnz .sg
.noshift:
        ld a,(cur_y)
        call yaddr
        ld a,(spr_x)
        rrca
        rrca
        rrca
        and 31
        add a,l
        ld l,a
        ld a,(spr_w)
        inc a
        ld b,a
        ld de,rowm
.wr:    ld a,(de)
        and (hl)
        ld c,a
        ld a,e
        add a,4
        ld e,a
        ld a,(de)
        or c
        ld (hl),a
        ld a,e
        sub 3
        ld e,a
        inc l
        djnz .wr
        ld hl,cur_y
        inc (hl)
        pop bc
        dec b
        jp nz,.row
        ret

; make cells "paper dominant": if more than half the pixels of a cell are
; ink, invert the cell and swap ink/paper (looks identical, but sprites then
; draw cleanly over it).  B=row C=col D=rows E=cols
norm_block:
.r:     push bc
        push de
.c:     push bc
        push de
        ld a,b
        add a,a
        add a,a
        add a,a
        call yaddr
        ld a,l
        add a,c
        ld l,a
        push hl
        ; popcount of 8 bytes
        ld d,0
        ld b,8
.pc:    ld a,(hl)
        and 15
        ld e,a
        push hl
        ld hl,nibcount
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        add a,d
        ld d,a
        pop hl
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 15
        push hl
        ld hl,nibcount
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        add a,d
        ld d,a
        pop hl
        inc h
        djnz .pc
        pop hl
        ld a,d
        cp 33
        jr c,.skip
        ld b,8
.inv:   ld a,(hl)
        cpl
        ld (hl),a
        inc h
        djnz .inv
        pop de
        pop bc
        push bc
        push de
        ; swap attr ink/paper
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,c
        add a,l
        ld l,a
        ld a,h
        adc a,ATTR/256
        ld h,a
        ld a,(hl)
        and 7
        rlca
        rlca
        rlca
        ld e,a
        ld a,(hl)
        rrca
        rrca
        rrca
        and 7
        or e
        ld e,a
        ld a,(hl)
        and 0xC0
        or e
        ld (hl),a
.skip:  pop de
        pop bc
        inc c
        dec e
        jr nz,.c
        pop de
        pop bc
        inc b
        dec d
        jr nz,.r
        ret

nibcount: db 0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4

; colour a block of cells: B=row C=col D=rows E=cols A=ink
ink_block:
        ld (.ink+1),a
.r:     push bc
        push de
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,c
        add a,l
        ld l,a
        ld a,h
        adc a,ATTR/256
        ld h,a
        ld b,e
.c:     ld a,(hl)
        rrca
        rrca
        rrca
        and 7                   ; paper
        ld c,a
.ink:   ld a,0
        cp c
        jr nz,.ok
        xor 7
.ok:    ld c,a
        ld a,(hl)
        and 0xF8
        or c
        ld (hl),a
        inc hl
        djnz .c
        pop de
        pop bc
        inc b
        dec d
        jr nz,.r
        ret

; ---- Wormwood save / restore / draw -----------------------------------------
pcol:   ld a,(px)
        rrca
        rrca
        rrca
        and 31
        ret

psave:
        ld a,(prow)
        ld (oldrow),a
        call rowtab
        call pcol
        ld (oldcol),a
        ld c,a
        ld de,SAVEBUF
        ld b,48
.l:     ld a,(ix+0)
        add a,c
        ld l,a
        ld h,(ix+1)
        inc ix
        inc ix
        ld a,(hl)
        ld (de),a
        inc l
        inc e
        ld a,(hl)
        ld (de),a
        inc l
        inc e
        ld a,(hl)
        ld (de),a
        inc l
        inc e
        ld a,(hl)
        ld (de),a
        inc e
        djnz .l
        ; attrs of the 6 rows
        ld a,(oldrow)
        call rowattr
        ld a,l
        add a,c
        ld l,a
        ld b,6
.a:     push bc
        ld bc,4
        ldir
        ld bc,28
        add hl,bc
        pop bc
        djnz .a
        ret

; A = character row -> IX = its LINETAB entry
rowtab: ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,LINETAB
        add hl,de
        push hl
        pop ix
        ret
; A = character row -> HL = attribute address of column 0 (keeps DE, BC)
rowattr:
        push de
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,ATTR
        add hl,de
        pop de
        ret

prestore:
        ld a,(oldrow)
        call rowtab
        ld a,(oldcol)
        ld c,a
        ld de,SAVEBUF
        ld b,48
.l:     ld a,(ix+0)
        add a,c
        ld l,a
        ld h,(ix+1)
        inc ix
        inc ix
        ld a,(de)
        ld (hl),a
        inc l
        inc e
        ld a,(de)
        ld (hl),a
        inc l
        inc e
        ld a,(de)
        ld (hl),a
        inc l
        inc e
        ld a,(de)
        ld (hl),a
        inc e
        djnz .l
        ld a,(oldrow)
        call rowattr
        ex de,hl
        ld hl,SAVEBUF+192
        ld a,e
        add a,c
        ld e,a
        ld b,6
.a:     push bc
        ld bc,4
        ldir
        ex de,hl
        ld bc,28
        add hl,bc
        ex de,hl
        pop bc
        djnz .a
        ret

; Wormwood's frames live in bank 1: page it in while he is drawn
; ---- the ending: a clean copy of the screen in bank 7 (the shadow screen) ----
shadow_save:
        di
        call .b7
        ld hl,0x4000
        ld de,0xC000
        ld bc,6912
        ldir
        jr shadow_out
.b7:    ld a,(curport)
        and 0xF8
        or 7
        ld bc,0x7FFD
        out (c),a
        ret
shadow_out:
        ld a,(curport)
        ld bc,0x7FFD
        out (c),a
        ei
        ret
; A = first line, B = lines, C = first column, E = width: copy the shadow back
shadow_rest:
        ld (.ln),a
        ld a,c
        ld (.col),a
        ld a,e
        ld (.wd),a
        di
        push bc
        call shadow_save.b7
        pop bc
.l:     push bc
        ld a,(.ln)
        call yaddr
        ld a,(.col)
        add a,l
        ld l,a
        ld d,h
        ld e,l
        ld a,h
        add a,0x80
        ld h,a
        ld a,(.wd)
        ld c,a
        ld b,0
        ldir
        ld hl,.ln
        inc (hl)
        pop bc
        djnz .l
        jr shadow_out
.ln:    db 0
.col:   db 0
.wd:    db 0
; A = first row, B = rows, D = first column, E = width: the shadow's colours back
shadow_attr:
        push af
        ld a,e
        ld (.w),a
        pop af
        push de
        call rowattr
        pop de
        ld a,d
        add a,l
        ld l,a
        di
        push bc
        push hl
        call shadow_save.b7
        pop hl
        pop bc
.r:     push bc
        push hl
        ld d,h
        ld e,l
        ld a,h
        add a,0x80
        ld h,a
        ld c,e
        ld a,(.w)
        ld b,0
        ld c,a
        ldir
        pop hl
        ld bc,32
        add hl,bc
        pop bc
        djnz .r
        jr shadow_out
.w:     db 0

pdraw:
        ld a,(curport)
        push af
        and 0xF8
        or 1
        ld (curport),a
        ld bc,0x7FFD
        out (c),a
        call .go
        pop af
        ld (curport),a
        ld bc,0x7FFD
        out (c),a
        ret
.go:    ld a,(prow)
        add a,a
        add a,a
        add a,a
        ld hl,wyoff             ; the ending draws him at any line
        add a,(hl)
        ld l,a
        ld h,0
        add hl,hl
        ld bc,LINETAB
        add hl,bc
        push hl
        pop iy
        ld a,(wfront)
        or a
        ld a,8                  ; front view while talking
        jr nz,.fr
        ld a,(anim)
        and 7                   ; side on: 8 walking frames
.fr:    add a,a
        ld c,a
        ld a,(px)
        and 4
        ld a,3
        jr z,.ns
        inc c
        inc a
.ns:    ld (spr_w),a
        ld a,c
        add a,a
        ld hl,worm_tab
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = sprite rows
        ld a,48
        ld (cur_y),a
        call pcol
        ld (.col1+1),a
        ld (.col2+1),a
        ld a,(wfront)
        or a
        jr nz,.row
        ld a,(pdir)
        or a
        jr nz,.flip
.row:   ld a,(iy+0)
.col1:  add a,0
        ld l,a
        ld h,(iy+1)
        inc iy
        inc iy
        ld a,(spr_w)
        ld c,a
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
        ld a,(cur_y)
        dec a
        ld (cur_y),a
        jr nz,.row
        jr .ink
.flip:  ; point DE at the last gfx byte of the first row
        ld a,(spr_w)
        add a,a
        dec a
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld b,FLIPTAB/256
.frow:  ld a,(iy+0)
.col2:  add a,0
        ld l,a
        ld h,(iy+1)
        inc iy
        inc iy
        ld a,(spr_w)
        ld (.cnt),a
.fb:    ld a,(de)
        ld c,a
        ld a,(bc)
        ex af,af'
        dec de
        ld a,(de)
        ld c,a
        ld a,(bc)
        and (hl)
        ld c,a
        ex af,af'
        or c
        ld (hl),a
        inc l
        dec de
        ld a,(.cnt)
        dec a
        ld (.cnt),a
        jr nz,.fb
        ; next row: DE += 4*W
        ld a,(spr_w)
        add a,a
        add a,a
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld a,(cur_y)
        dec a
        ld (cur_y),a
        jr nz,.frow
.ink:   call pcol               ; colour him like the loading screen, by row
        ld c,a
        ld b,0
        ld a,(prow)
        call rowattr
        add hl,bc
        ld de,wcols
        ld b,6
.ir:    push bc
        ld b,4
.ic:    ld a,(hl)
        and 0x78                ; keep the paper (and bright)
        ld c,a
        ld a,(de)
        rlca
        rlca
        rlca
        xor c
        and 0x38
        ld a,(de)
        jr nz,.ik
        xor a                   ; same as the paper: black
.ik:    or c
        ld (hl),a
        inc hl
        djnz .ic
        inc de
        ld bc,28
        add hl,bc
        pop bc
        djnz .ir
        ret
.cnt:   db 0
wcols:  db 4,4,2,2,2,3

