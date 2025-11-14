# login.py
import pygame
import sqlite3
import hashlib
import register  # imported here; register.register_screen() will be called when needed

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

def login_screen(w=400, h=300):
    """Show login GUI. Return username on success, None otherwise."""
    _create_table()
    pygame.init()
    screen = pygame.display.set_mode((w, h))
    pygame.display.set_caption("Login")
    f = pygame.font.SysFont(None, 24)

    # UI layout
    inp_w = 220
    uname_rect = pygame.Rect((w - inp_w) // 2, 70, inp_w, 32)
    pwd_rect = pygame.Rect((w - inp_w) // 2, 120, inp_w, 32)
    login_btn = pygame.Rect((w - 140) // 2, 180, 60, 32)
    reg_btn = pygame.Rect((w + 20) // 2, 180, 80, 32)

    uname = ""
    pwd = ""
    active = None  # 'u' or 'p'
    msg = ""

    clock = pygame.time.Clock()
    running = True
    while running:
        clock.tick(30)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                return None
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if uname_rect.collidepoint(ev.pos):
                    active = 'u'
                elif pwd_rect.collidepoint(ev.pos):
                    active = 'p'
                elif login_btn.collidepoint(ev.pos):
                    # attempt login
                    con = sqlite3.connect(DB)
                    cur = con.cursor()
                    cur.execute("SELECT pwd FROM users WHERE uname = ?", (uname,))
                    row = cur.fetchone()
                    con.close()
                    if row and row[0] == _hash(pwd):
                        pygame.quit()
                        return uname  # success
                    else:
                        msg = "Invalid username or password"
                elif reg_btn.collidepoint(ev.pos):
                    # run register screen
                    res = register.register_screen()
                    # If register_screen returns True, show message
                    if res is True:
                        msg = "Registered. You can login."
                else:
                    active = None
            if ev.type == pygame.KEYDOWN and active:
                if ev.key == pygame.K_RETURN:
                    if active == 'u':
                        active = 'p'
                    else:
                        # attempt login
                        con = sqlite3.connect(DB)
                        cur = con.cursor()
                        cur.execute("SELECT pwd FROM users WHERE uname = ?", (uname,))
                        row = cur.fetchone()
                        con.close()
                        if row and row[0] == _hash(pwd):
                            pygame.quit()
                            return uname
                        else:
                            msg = "Invalid username or password"
                elif ev.key == pygame.K_BACKSPACE:
                    if active == 'u':
                        uname = uname[:-1]
                    else:
                        pwd = pwd[:-1]
                else:
                    ch = ev.unicode
                    if ch and len(ch) == 1:
                        if active == 'u' and len(uname) < 20:
                            uname += ch
                        elif active == 'p' and len(pwd) < 20:
                            pwd += ch

        # draw
        screen.fill((80, 180, 255))
        title = f.render("FLAPPY LOGIN", True, (10, 10, 10))
        screen.blit(title, ((w - title.get_width()) // 2, 20))

        # labels
        screen.blit(f.render("Username:", True, (0,0,0)), (uname_rect.x, uname_rect.y - 20))
        screen.blit(f.render("Password:", True, (0,0,0)), (pwd_rect.x, pwd_rect.y - 20))

        # input boxes
        pygame.draw.rect(screen, (255,255,255), uname_rect, 0)
        pygame.draw.rect(screen, (255,255,255), pwd_rect, 0)
        pygame.draw.rect(screen, (0,0,0), uname_rect, 2 if active == 'u' else 1)
        pygame.draw.rect(screen, (0,0,0), pwd_rect, 2 if active == 'p' else 1)

        screen.blit(f.render(uname, True, (0,0,0)), (uname_rect.x+6, uname_rect.y+6))
        # show '*' for password
        screen.blit(f.render('*' * len(pwd), True, (0,0,0)), (pwd_rect.x+6, pwd_rect.y+6))

        # buttons
        pygame.draw.rect(screen, (200,200,200), login_btn)
        pygame.draw.rect(screen, (200,200,200), reg_btn)
        screen.blit(f.render("Login", True, (0,0,0)), (login_btn.x+8, login_btn.y+6))
        screen.blit(f.render("Register", True, (0,0,0)), (reg_btn.x+6, reg_btn.y+6))

        # message
        if msg:
            screen.blit(f.render(msg, True, (255,0,0)), ((w - f.size(msg)[0]) // 2, 230))

        pygame.display.flip()

    pygame.quit()
    return None


if __name__ == "__main__":
    # quick test
    u = login_screen()
    print("result:", u)
    if u:
        print("Logged in as:", u)
    else:
        print("Login cancelled or failed.")