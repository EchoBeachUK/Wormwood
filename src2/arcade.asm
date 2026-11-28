; =============================================================================
;  Two more arcade machines in the laundrette (round 4): HIGH OR LOW and
;  CATCH THE SOAP. Both use the WASH 'N' WIN cabinet picture and play in a
;  black box (rows 4..12, columns 6..25) drawn with coloured attribute cells.
;  A win pays one token.
; =============================================================================
ac_n:    db 0                   ; right guesses / soaps caught
ac_miss: db 0
ac_cur:  db 0                   ; number shown / bucket column
ac_old:  db 0                   ; last number / soap column
ac_k:    db 0                   ; key pressed / soap row
ac_t:    db 0                   ; fall timer
ac_col:  db 0                   ; big digit colour

; HL = title
arcade_open:
        push hl
        ld a,P_CAB
        call show_pic_panel
        pop hl
        push hl
        ld b,2
        ld a,0x5E
        call print_centre
        pop hl
        call panel_title
        ld a,32
.cl:    push af
        call yaddr
        ld a,l
        add a,6
        ld l,a
        ld b,20
.z:     ld (hl),0
        inc l
        djnz .z
        pop af
        inc a
        cp 104
        jr nz,.cl
        call draw_status
        ld hl,0
        ld (lastmsg),hl
        xor a
        ld (ac_n),a
        ld (ac_miss),a
        jp wait_release

; A = attribute for the whole box
box_fill:
        ld hl,ATTR+4*32+6
        ld c,9
.r:     ld b,20
.c:     ld (hl),a
        inc hl
        djnz .c
        ld de,12
        add hl,de
        dec c
        jr nz,.r
        ret

; B = row, C = column, A = attribute
cell:   push af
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
        ld de,ATTR
        add hl,de
        pop af
        ld (hl),a
        ret

; win a token, then back to the room
ac_win: ld hl,coins
        inc (hl)
        call draw_status
        ld hl,msg_acwin
        call force_msg
        ld hl,jingle_win
        call tune
        jr ac_end
ac_lose:
        ld hl,msg_aclose
        call force_msg
        ld hl,jingle_sad
        call tune
ac_end: call wait_key
        jp leave_machine

; ---- HIGH OR LOW ---------------------------------------------------------------------
hilo:   ld sp,STACKTOP
        ld hl,s_hilo
        call arcade_open
        ld hl,s_hlhelp
        ld b,14
        ld a,0x5F
        call print_centre
        ld hl,msg_hl
        call force_msg
        call .new
.loop:  halt
        call poll
        call chase_lights
        ld a,(press)
        bit 4,a
        jp nz,leave_machine
        and 12
        jr z,.loop
        ld (ac_k),a
        ld a,(ac_cur)
        ld (ac_old),a
        call .new
        ld a,(ac_cur)
        ld b,a
        ld a,(ac_old)
        cp b                    ; carry: it went up
        ld a,(ac_k)
        jr c,.up
        cp 4
        jr .chk
.up:    cp 8
.chk:   jp nz,ac_lose
        call blip
        ld hl,ac_n
        inc (hl)
        ld a,(hl)
        cp 4
        jp z,ac_win
        call .lamps
        jr .loop
; a new number 1..9, not the same as the last one
.new:   call rnd8
        and 15
        cp 9
        jr nc,.new
        inc a
        ld hl,ac_old
        cp (hl)
        jr z,.new
        ld (ac_cur),a
        xor a
        call box_fill
        ld a,0x30               ; yellow paper
        ld (ac_col),a
        ld a,(ac_cur)
        add a,'0'
        call draw_big
.lamps: ld a,(ac_n)
        ld e,a
        ld bc,0x0C0F
        ld d,4
.lp:    ld a,0x08               ; blue: not yet
        dec e
        jp m,$+5
        ld a,0x20               ; green: got it
        push de
        push bc
        call cell
        pop bc
        pop de
        inc c
        inc c
        dec d
        jr nz,.lp
        ret

; A = character: drawn 8 cells x 8 rows at row 4, column 12
draw_big:
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,0x3C00
        add hl,de
        ld de,ATTR+4*32+12
        ld b,8
.r:     ld c,(hl)
        push bc
        ld b,8
.c:     xor a
        sla c
        jr nc,.p
        ld a,(ac_col)
.p:     ld (de),a
        inc de
        djnz .c
        pop bc
        inc hl
        ex de,hl
        ld a,24
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ex de,hl
        djnz .r
        ret

; ---- CATCH THE SOAP --------------------------------------------------------------------
catch:  ld sp,STACKTOP
        ld hl,s_catch
        call arcade_open
        ld hl,s_cshelp
        ld b,14
        ld a,0x5F
        call print_centre
        ld hl,msg_cs
        call force_msg
        ld a,14
        ld (ac_cur),a
        call .drop
.loop:  halt
        call poll
        call chase_lights
        ld a,(press)
        bit 3,a
        jp nz,leave_machine
        ld a,(frames)
        and 1
        jr nz,.fall
        ld a,(inp)
        ld b,a
        ld a,(ac_cur)
        bit 0,b
        jr z,.nr
        cp 23
        jr nc,.nr
        inc a
.nr:    bit 1,b
        jr z,.nl
        cp 7
        jr c,.nl
        dec a
.nl:    ld (ac_cur),a
.fall:  ld hl,ac_t
        dec (hl)
        jr nz,.draw
        ld a,(ac_n)
        cpl
        and 7
        add a,3                 ; faster as you go
        ld (hl),a
        ld hl,ac_k
        inc (hl)
        ld a,(hl)
        cp 12
        jr c,.draw
        ld a,(ac_cur)
        ld b,a
        ld a,(ac_old)
        sub b
        cp 3
        jr c,.got
        call click
        ld hl,ac_miss
        inc (hl)
        ld a,(hl)
        cp 3
        jp z,ac_lose
        jr .next
.got:   call blip
        ld hl,ac_n
        inc (hl)
        ld a,(hl)
        cp 8
        jp z,ac_win
.next:  call .drop
.draw:  xor a
        call box_fill
        ld a,(ac_k)             ; the soap
        ld b,a
        ld a,(ac_old)
        ld c,a
        ld a,0x78
        call cell
        ld a,(ac_cur)           ; the bucket
        ld c,a
        ld b,12
        ld d,3
.bk:    ld a,0x30
        push bc
        push de
        call cell
        pop de
        pop bc
        inc c
        dec d
        jr nz,.bk
        ld a,(ac_n)             ; caught (green) and missed (red) on the top row
        or a
        jr z,.nm
        ld b,a
        ld c,6
.sc:    push bc
        ld b,4
        ld a,0x20
        call cell
        pop bc
        inc c
        djnz .sc
.nm:    ld a,(ac_miss)
        or a
        jp z,.loop
        ld b,a
        ld c,25
.ms:    push bc
        ld b,4
        ld a,0x10
        call cell
        pop bc
        dec c
        djnz .ms
        jp .loop
.drop:  ld a,5
        ld (ac_k),a
        ld a,1
        ld (ac_t),a
.rc:    call rnd8
        and 31
        cp 20
        jr nc,.rc
        add a,6
        ld (ac_old),a
        ret
