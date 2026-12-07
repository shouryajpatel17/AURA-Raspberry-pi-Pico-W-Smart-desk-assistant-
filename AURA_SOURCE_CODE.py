4065
4066
4067
4068
4069
4070
4071
4072
4073
4074
4075
4076
4077
4078
4079
4080
4081
4082
4083
4084
4085
4086
4087
4088
4089
4090
4091
4092
4093
4094
4095
4096
4097
4098
4099
4100
4101
4102
4103
4104
4105
4106
4107
4108
4109
4110
4111
4112
4113
4114
4115
4116
4117
4118
4119
4120
4121
4122
4123
4124
4125
4126
4127
4128
4129
4130
4131
4132
4133
4134
4135
4136
4137
4138
4139
4140
4141
4142
4143
4144
4145
4146
4147
4148
4149
4150
4151
4152
4153
4154
4155
4156
4157
4158
4159
4160
4161
4162
4163
4164
4165
4166
4167
4168
4169
4170
4171
4172
4173
4174
4175
4176
4177
4178
4179
4180
4181
4182
4183
4184
4185
4186
4187
4188
4189
4190
4191
4192
        text(144 + i * 8, 152, "#", BOOT_GREEN, BLACK)
        wait(16)
    typ(8, 172, "> LAUNCHING AURA", BOOT_GREEN)
    for k in range(6):
        skip()
        rect(142, 172, 6, 8, BOOT_GREEN if k % 2 == 0 else BLACK)
        wait(110)
    rect(0, 0, W, H, BOOT_DIM)
    wait(40)
    rect(0, 0, W, H, BLACK)
    wait(60)


def run():
    tasks_load()
    known_load()
    game_load()
    boot_sequence()
    splash()
    if not have_cal:
        calibrate_touch(12000)
        splash()
    if USE_THREAD:
        try:
            _thread.stack_size(CF("THREAD_STACK", 32768))
        except Exception:
            pass
        try:
            _thread.start_new_thread(net_thread, ())
        except Exception as e:
            print("thread:", e)
    else:
        net_init()
    time.sleep_ms(300)
    gc.collect()
    set_page(HOME)
    last_sec = last_tick = last_net = time.ticks_ms()
    while True:
        try:
            now = time.ticks_ms()
            poll_touch()
            if not USE_THREAD and time.ticks_diff(now, last_net) >= 40:
                try:
                    net_step()
                except Exception as e:
                    sys.print_exception(e)
                    S["status"] = "NET ERR"
                    gc.collect()
                last_net = time.ticks_ms()
            drain_uiq()
            focus_tick(now)
            if BN["on"]:
                if buzzer:
                    buzzer.duty_u16(20000 if (now // 250) & 1 else 0)
                if time.ticks_diff(BN["until"], now) <= 0:
                    end_banner()
            if SL["on"]:
                sleep_tick(now)
                if SL["hold"] and touching and time.ticks_diff(now, SL["hold"]) > 1000:
                    sleep_exit()
                if time.ticks_diff(now, last_sec) >= 1000:
                    last_sec = now
                    gc.collect()
            elif saver_on:
                if time.ticks_diff(now, last_tick) >= 500:
                    last_tick = now
                    saver_draw(now)
            else:
                if (saver_enabled and not sp["playing"] and not FC["run"] and not BN["on"] and
                        not game_running() and time.ticks_diff(now, last_activity) > SAVER_S * 1000):
                    enter_saver()
                elif page == GAME:
                    if not BN["on"]:
                        TICK[page](now)
                    if time.ticks_diff(now, last_tick) >= 500:
                        last_tick = now
                        draw_status()
                elif time.ticks_diff(now, last_tick) >= 80 and not touching:
                    last_tick = now
                    draw_status()
                    if not BN["on"]:
                        TICK[page](now)
                if time.ticks_diff(now, last_sec) >= 1000:
                    last_sec = now
                    reminder_tick(now)
                    gc.collect()
            time.sleep_ms(3)
        except Exception as e:
            sys.print_exception(e)
            rect(0, 226, W, 14, CORAL)
            text(4, 229, str(e)[:38], WHITE, CORAL)
            time.sleep_ms(1500)


def crash_screen(e):
    try:
        import io
        buf = io.StringIO()
        sys.print_exception(e, buf)
        txt = buf.getvalue()
    except Exception:
        txt = repr(e)
    print(txt)
    try:
        with open("crash.txt", "w") as f:
            f.write(txt)
    except Exception:
        pass
    try:
        rect(0, 0, W, H, CORAL)
        text(4, 4, "AURA CRASHED", WHITE, CORAL, 2)
        lines = []
        for ln in txt.replace("\r", "").split("\n"):
            while len(ln) > 38:
                lines.append(ln[:38])
                ln = ln[38:]
            lines.append(ln)
        for i, ln in enumerate(lines[-24:]):
            text(4, 28 + i * 9, ln, WHITE, CORAL)
    except Exception:
        pass
    time.sleep(20)
    reset()


try:
    AURA_TEST
except NameError:
