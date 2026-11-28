import sys
T=["RND","INKEY$","PI","FN ","POINT ","SCREEN$ ","ATTR ","AT ","TAB ","VAL$ ","CODE ","VAL ","LEN ","SIN ","COS ","TAN ","ASN ","ACS ","ATN ","LN ","EXP ","INT ","SQR ","SGN ","ABS ","PEEK ","IN ","USR ","STR$ ","CHR$ ","NOT ","BIN ","OR "," AND ","<=",">=","<>"," LINE "," THEN "," TO "," STEP "," DEF FN "," CAT "," FORMAT "," MOVE "," ERASE "," OPEN #"," CLOSE #"," MERGE "," VERIFY "," BEEP "," CIRCLE "," INK "," PAPER "," FLASH "," BRIGHT "," INVERSE "," OVER "," OUT "," LPRINT "," LLIST "," STOP "," READ "," DATA "," RESTORE "," NEW "," BORDER "," CONTINUE "," DIM "," REM "," FOR "," GO TO "," GO SUB "," INPUT "," LOAD "," LIST "," LET "," PAUSE "," NEXT "," POKE "," PRINT "," PLOT "," RUN "," SAVE "," RANDOMIZE "," IF "," CLS "," DRAW "," CLEAR "," RETURN "," COPY "]
d=open(sys.argv[1],'rb').read(); p=0
while p+4<=len(d):
    ln=d[p]<<8|d[p+1]; L=d[p+2]|d[p+3]<<8; body=d[p+4:p+4+L]; p+=4+L
    if ln>=16384: print('(vars follow)'); break
    s=''; i=0; rem=False
    while i<len(body):
        c=body[i]
        if c==14 and not rem: i+=6; continue
        if c==13: break
        if c>=0xA5: s+=T[c-0xA5]; rem = rem or c==0xEA
        elif c>=0x90: s+='{UDG%c}'%(c-0x90+65)
        elif c>=0x80: s+='{blk%x}'%c
        elif c>=32: s+=chr(c)
        elif c in(16,17,18,19,20,21,22,23):
            n={22:2,23:2}.get(c,1); s+='{%d:%s}'%(c,','.join(str(x) for x in body[i+1:i+1+n])); i+=n
        else: s+='{%d}'%c
        i+=1
    print(ln,s)
