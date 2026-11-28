; =============================================================================
;  Input
; =============================================================================
; returns A = bits 0 right 1 left 2 down 3 up 4 fire
read_input:
        ; keyboard, through the (redefinable) key table
        ld c,0
        ld hl,keytab+8          ; fire first, then up, down, left, right
        ld b,5
.kl:    sla c
        ld a,(hl)
        in a,(254)
        inc hl
        and (hl)
        jr nz,.nk
        set 0,c
.nk:    dec hl
        dec hl
        dec hl
        djnz .kl
        ld a,(ctrl)
        cp 2
        jr nz,.notk
        in a,(0x1F)
        and 0x1F
        or c
        ld c,a
        jr .done
.notk:  cp 3
        jr nz,.nots
        ; protek / cursor: 5 left 6 down 7 up 8 right 0 fire
        ld a,0xF7
        in a,(254)
        bit 4,a
        jr nz,$+4
        set 1,c
        ld a,0xEF
        in a,(254)
        bit 4,a
        jr nz,$+4
        set 2,c
        bit 3,a
        jr nz,$+4
        set 3,c
        bit 2,a
        jr nz,$+4
        set 0,c
        bit 0,a
        jr nz,$+4
        set 4,c
        jr .done
.nots:  cp 4
        jr nz,.done
        ; sinclair IF2: 6 left 7 right 8 down 9 up 0 fire
        ld a,0xEF
        in a,(254)
        bit 4,a
        jr nz,$+4
        set 1,c
        bit 3,a
        jr nz,$+4
        set 0,c
        bit 2,a
        jr nz,$+4
        set 2,c
        bit 1,a
        jr nz,$+4
        set 3,c
        bit 0,a
        jr nz,$+4
        set 4,c
.done:  ld a,c
        ret

; read input and compute newly pressed bits
poll:   call read_input
        ld (inp),a
        ld b,a
        ld a,(pinp)
        cpl
        and b
        ld (press),a
        ld a,b
        ld (pinp),a
        ret

; any key on the keyboard or fire?
anykey: xor a
        in a,(254)
        cpl
        and 0x1F
        ret nz
        call read_input
        and 0x10
        ret

wait_release:
        halt
        call anykey
        jr nz,wait_release
        ret

wait_key:
        call wait_release
.w:     halt
        call anykey
        jr z,.w
        call wait_release
        ret
