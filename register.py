# register.py
import pygame
import sqlite3
import hashlib

DB = "users.db"

def _create_table():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("""
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uname TEXT UNIQUE NOT NULL,
        pwd TEXT NOT NULL
      )
    """)
    con.commit()
    con.close()

def _hash(p):
    return hashlib.sha256(p.encode()).hexdigest()

def register_screen(w=420, h=360):
    """
    Show register GUI. Return True on success, False otherwise.

    IMPORTANT: this function DOES NOT call pygame.init() or pygame.quit().
    Caller (e.g. login_screen()) should manage pygame init/quit and the display.
    """
    _create_table()
    # assume pygame already initialized by caller
    screen = pygame.display.set_mode((w, h))
    pygame.display.set_caption("Register")
    f = pygame.font.SysFont(None, 22)

    inp_w = 260
    u_rect = pygame.Rect((w - inp_w)//2, 60, inp_w, 30)
    p_rect = pygame.Rect((w - inp_w)//2, 110, inp_w, 30)
    c_rect = pygame.Rect((w - inp_w)//2, 160, inp_w, 30)
    reg_btn = pygame.Rect((w - 120)//2, 220, 80, 30)
    back_btn = pygame.Rect((w + 20)//2, 220, 80, 30)

    u = ""
    p = ""
    c = ""
    active = None
    msg = ""

    clock = pygame.time.Clock()
    running = True
    while running:
        clock.tick(30)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                # don't call pygame.quit() here; let caller handle it
                return False
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if u_rect.collidepoint(ev.pos):
                    active = 'u'
                elif p_rect.collidepoint(ev.pos):
                    active = 'p'
                elif c_rect.collidepoint(ev.pos):
                    active = 'c'
                elif reg_btn.collidepoint(ev.pos):
                    # attempt register
                    if not u or not p:
                        msg = "Fill all fields"
                    elif p != c:
                        msg = "Passwords do not match"
                    else:
                        con = sqlite3.connect(DB)
                        cur = con.cursor()
                        try:
                            cur.execute("INSERT INTO users (uname, pwd) VALUES (?, ?)", (u, _hash(p)))
                            con.commit()
                            con.close()
                            return True
                        except sqlite3.IntegrityError:
                            con.close()
                            msg = "Username taken"
                elif back_btn.collidepoint(ev.pos):
                    return False
                else:
                    active = None
            if ev.type == pygame.KEYDOWN and active:
                if ev.key == pygame.K_RETURN:
                    # move to next field
                    if active == 'u':
                        active = 'p'
                    elif active == 'p':
                        active = 'c'
                    else:
                        active = None
                elif ev.key == pygame.K_BACKSPACE:
                    if active == 'u':
                        u = u[:-1]
                    elif active == 'p':
                        p = p[:-1]
                    else:
                        c = c[:-1]
                else:
                    ch = ev.unicode
                    if ch and len(ch) == 1:
                        if active == 'u' and len(u) < 20:
                            u += ch
                        elif active == 'p' and len(p) < 20:
                            p += ch
                        elif active == 'c' and len(c) < 20:
                            c += ch

        # draw
        screen.fill((200, 230, 255))
        screen.blit(f.render("REGISTER", True, (10,10,10)), ((w - 80)//2, 18))

        screen.blit(f.render("Username:", True, (0,0,0)), (u_rect.x, u_rect.y - 18))
        screen.blit(f.render("Password:", True, (0,0,0)), (p_rect.x, p_rect.y - 18))
        screen.blit(f.render("Confirm:", True, (0,0,0)), (c_rect.x, c_rect.y - 18))

        pygame.draw.rect(screen, (255,255,255), u_rect)
        pygame.draw.rect(screen, (255,255,255), p_rect)
        pygame.draw.rect(screen, (255,255,255), c_rect)

        pygame.draw.rect(screen, (0,0,0), u_rect, 2 if active == 'u' else 1)
        pygame.draw.rect(screen, (0,0,0), p_rect, 2 if active == 'p' else 1)
        pygame.draw.rect(screen, (0,0,0), c_rect, 2 if active == 'c' else 1)

        screen.blit(f.render(u, True, (0,0,0)), (u_rect.x + 6, u_rect.y + 6))
        screen.blit(f.render('*' * len(p), True, (0,0,0)), (p_rect.x + 6, p_rect.y + 6))
        screen.blit(f.render('*' * len(c), True, (0,0,0)), (c_rect.x + 6, c_rect.y + 6))

        pygame.draw.rect(screen, (180,180,180), reg_btn)
        pygame.draw.rect(screen, (180,180,180), back_btn)
        screen.blit(f.render("Register", True, (0,0,0)), (reg_btn.x + 6, reg_btn.y + 6))
        screen.blit(f.render("Back", True, (0,0,0)), (back_btn.x + 22, back_btn.y + 6))

        if msg:
            screen.blit(f.render(msg, True, (255,0,0)), ((w - f.size(msg)[0]) // 2, 270))

        pygame.display.flip()

    return False

# allow standalone testing (this will init/quit pygame)
if __name__ == "__main__":
    pygame.init()
    ok = register_screen()
    print("registered:", ok)
    pygame.quit()
