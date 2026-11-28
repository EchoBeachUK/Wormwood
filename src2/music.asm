; =============================================================================
;  AY music player (lives in bank 7, called from the ISR with bank 7 paged)
;  Song data comes from gen_music.py (gen/music_data.asm).
;  Channel stream: note,len  (note 0 = rest)   0xFE,n = instrument   0xFF = loop
;                  0xFD = stop (song ends)
;  Instruments: 0 lead  1 bass  2 drums (note 1 kick, 2 snare, 3 hat)  3 boing
;               4 wobble
; =============================================================================
CH_PTR   equ 0
CH_START equ 2
CH_CNT   equ 4
CH_INS   equ 5
CH_VOL   equ 6
CH_PER   equ 7
CH_TGT   equ 9
CH_AGE   equ 11
CH_NOISE equ 12                 ; 1 = channel uses noise this note
CHSIZE   equ 13

; A = song number: start it
mus_init:
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl               ; *6
        ld de,song_table
        add hl,de
        ld ix,mus_ch
        ld b,3
.c:     ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (ix+CH_PTR),e
        ld (ix+CH_PTR+1),d
        ld (ix+CH_START),e
        ld (ix+CH_START+1),d
        ld (ix+CH_CNT),1
        ld (ix+CH_INS),0
        ld (ix+CH_VOL),0
        ld (ix+CH_NOISE),0
        ld de,CHSIZE
        add ix,de
        djnz .c
        ld a,1
        ld (mus_run),a
        ret

mus_silence:
        xor a
        ld (mus_run),a
        ld a,8
        ld e,0
        call ay_w
        ld a,9
        call ay_w
        ld a,10
        call ay_w
        ld a,7
        ld e,0x3F
        jp ay_w

; A = register, E = value
ay_w:   push bc
        ld bc,0xFFFD
        out (c),a
        ld b,0xBF
        out (c),e
        pop bc
        ret

; one 50Hz tick
mus_tick:
        ld a,(mus_run)
        or a
        ret z
        ld ix,mus_ch
        ld b,3
.ch:    push bc
        dec (ix+CH_CNT)
        call z,mus_event
        call mus_env
        ld de,CHSIZE
        add ix,de
        pop bc
        djnz .ch
        ; write registers
        ld ix,mus_ch
        xor a                   ; tone period regs 0..5
        ld b,3
.wp:    push bc
        ld e,(ix+CH_PER)
        call ay_w
        inc a
        ld e,(ix+CH_PER+1)
        call ay_w
        inc a
        ld de,CHSIZE
        add ix,de
        pop bc
        djnz .wp
        ld ix,mus_ch
        ld a,8
        ld b,3
.wv:    ld e,(ix+CH_VOL)
        call ay_w
        inc a
        ld de,CHSIZE
        add ix,de
        djnz .wv
        ; mixer: tones on, noise on channel C only for snare/hat
        ld a,(mus_ch+2*CHSIZE+CH_NOISE)
        or a
        ld e,0x38
        jr z,.mx
        ld e,a
        ld a,6
        call ay_w
        ld e,0x1C               ; tone C off, noise C on
.mx:    ld a,7
        jp ay_w

; read the next event for channel IX
mus_event:
.again: ld l,(ix+CH_PTR)
        ld h,(ix+CH_PTR+1)
        ld a,(hl)
        inc hl
        cp 0xFF
        jr nz,.nl
        ld a,(ix+CH_START)
        ld (ix+CH_PTR),a
        ld a,(ix+CH_START+1)
        ld (ix+CH_PTR+1),a
        jr .again
.nl:    cp 0xFD
        jr nz,.ns
        ld (ix+CH_CNT),255
        ld (ix+CH_VOL),0
        dec hl
        ld (ix+CH_PTR),l
        ld (ix+CH_PTR+1),h
        ret
.ns:    cp 0xFE
        jr nz,.note
        ld a,(hl)
        inc hl
        ld (ix+CH_INS),a
        ld (ix+CH_PTR),l
        ld (ix+CH_PTR+1),h
        jr .again
.note:  ld c,a
        ld a,(hl)
        inc hl
        ld (ix+CH_CNT),a
        ld (ix+CH_PTR),l
        ld (ix+CH_PTR+1),h
        ld (ix+CH_AGE),0
        ld (ix+CH_NOISE),0
        ld a,c
        or a
        jr nz,.on
        ld (ix+CH_VOL),0
        ret
.on:    ld a,(ix+CH_INS)
        cp 2
        jr z,.drum
        ld a,c
        add a,a
        ld l,a
        ld h,0
        ld de,note_tab
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (ix+CH_TGT),e
        ld (ix+CH_TGT+1),d
        ld (ix+CH_PER),e
        ld (ix+CH_PER+1),d
        ld a,(ix+CH_INS)
        cp 3
        jr nz,.v
        ; boing: start an octave and a bit below and slide up
        ex de,hl
        add hl,hl
        ld (ix+CH_PER),l
        ld (ix+CH_PER+1),h
.v:     ld a,(ix+CH_INS)
        cp 1
        ld a,14
        jr z,.sv
        ld a,13
.sv:    ld (ix+CH_VOL),a
        ret
.drum:  ld a,c
        cp 1
        jr nz,.sn
        ld (ix+CH_PER),0x00     ; kick: low tone that drops
        ld (ix+CH_PER+1),0x02
        ld (ix+CH_VOL),15
        ret
.sn:    cp 2
        jr nz,.hat
        ld (ix+CH_NOISE),8
        ld (ix+CH_VOL),14
        ret
.hat:   ld (ix+CH_NOISE),1
        ld (ix+CH_VOL),10
        ret

; per tick volume/pitch shaping for channel IX
mus_env:
        inc (ix+CH_AGE)
        ld a,(ix+CH_VOL)
        or a
        ret z
        ld a,(ix+CH_INS)
        cp 2
        jr z,.drum
        cp 3
        jr z,.boing
        cp 4
        jr z,.wob
        cp 1
        jr z,.bass
        ; lead: slow decay to 9
        ld a,(ix+CH_AGE)
        and 3
        ret nz
        ld a,(ix+CH_VOL)
        cp 10
        ret c
        dec (ix+CH_VOL)
        ret
.bass:  ld a,(ix+CH_AGE)
        and 1
        ret nz
        ld a,(ix+CH_VOL)
        cp 8
        ret c
        dec (ix+CH_VOL)
        ret
.drum:  ld a,(ix+CH_NOISE)
        or a
        jr nz,.nz
        ; kick: pitch drops, volume falls fast
        ld l,(ix+CH_PER)
        ld h,(ix+CH_PER+1)
        ld de,0x0060
        add hl,de
        ld (ix+CH_PER),l
        ld (ix+CH_PER+1),h
.nz:    ld a,(ix+CH_VOL)
        sub 3
        jr nc,$+3
        xor a
        ld (ix+CH_VOL),a
        ret
.boing: ; period -= (period - target)/4
        ld l,(ix+CH_PER)
        ld h,(ix+CH_PER+1)
        ld e,(ix+CH_TGT)
        ld d,(ix+CH_TGT+1)
        or a
        sbc hl,de
        srl h
        rr l
        srl h
        rr l
        add hl,de
        ld (ix+CH_PER),l
        ld (ix+CH_PER+1),h
        ret
.wob:   ; vibrato: wobble the period up and down
        ld l,(ix+CH_TGT)
        ld h,(ix+CH_TGT+1)
        ld a,(ix+CH_AGE)
        and 4
        jr z,.wd
        ld de,6
        add hl,de
.wd:    ld (ix+CH_PER),l
        ld (ix+CH_PER+1),h
        ret

mus_run: db 0
mus_ch:  ds 3*CHSIZE

        include "gen/music_data.asm"
