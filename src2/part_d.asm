; =============================================================================
;  Sound (beeper)
; =============================================================================
; D = pitch delay, E = cycles
beep:
.l:     ld a,0x10
        out (254),a
        ld b,d
.d1:    djnz .d1
        xor a
        out (254),a
        ld b,d
.d2:    djnz .d2
        dec e
        jr nz,.l
        ret

blip:   ld de,0x2010
        jp beep
click:  ld de,0x0804
        jp beep
step_snd:
        ld de,0x6002
        jp beep

; HL = list of (pitch, cycles) pairs, 0 ends
tune:   ld a,(hl)
        or a
        ret z
        ld d,a
        inc hl
        ld e,(hl)
        inc hl
        push hl
        call beep
        pop hl
        jr tune

jingle_got:  db 80,40, 60,50, 40,70, 0
jingle_win:  db 90,40, 70,40, 55,50, 45,60, 35,80, 30,120, 0
jingle_sad:  db 120,30, 140,30, 170,40, 0
jingle_title: db 100,30, 90,30, 80,30, 60,60, 80,30, 60,90, 0
