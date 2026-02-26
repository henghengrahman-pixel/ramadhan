import os
import logging
from datetime import datetime, timedelta
import pytz

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger

from telegram import Bot
from telegram.constants import ParseMode

# =========================
# ENV (Railway Variables)
# =========================
BOT_TOKEN = (os.getenv("BOT_TOKEN") or "").strip()
TARGET_CHAT_ID = (os.getenv("TARGET_CHAT_ID") or "").strip()  # contoh: @distro_poipet atau -100xxxxxxxxxx
TZ_NAME = (os.getenv("TZ") or "Asia/Phnom_Penh").strip()

if not BOT_TOKEN:
    raise SystemExit("ERROR: BOT_TOKEN belum di-set di Railway Variables.")
if not TARGET_CHAT_ID:
    raise SystemExit("ERROR: TARGET_CHAT_ID belum di-set (username channel atau chat id).")

TZ = pytz.timezone(TZ_NAME)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("mawar-ramadan-bot")

bot = Bot(token=BOT_TOKEN)

# =========================
# JADWAL (sesuai tabel kamu)
# date: YYYY-MM-DD, imsak: HH:MM (24h), iftar: HH:MM (24h)
# =========================
RAMADAN = [
    {"date": "2026-02-18", "imsak": "05:20", "iftar": "18:16"},
    {"date": "2026-02-19", "imsak": "05:20", "iftar": "18:17"},
    {"date": "2026-02-20", "imsak": "05:19", "iftar": "18:17"},
    {"date": "2026-02-21", "imsak": "05:19", "iftar": "18:17"},
    {"date": "2026-02-22", "imsak": "05:19", "iftar": "18:17"},
    {"date": "2026-02-23", "imsak": "05:18", "iftar": "18:18"},
    {"date": "2026-02-24", "imsak": "05:18", "iftar": "18:18"},
    {"date": "2026-02-25", "imsak": "05:17", "iftar": "18:18"},
    {"date": "2026-02-26", "imsak": "05:17", "iftar": "18:18"},
    {"date": "2026-02-27", "imsak": "05:16", "iftar": "18:18"},
    {"date": "2026-02-28", "imsak": "05:16", "iftar": "18:19"},
    {"date": "2026-03-01", "imsak": "05:15", "iftar": "18:19"},
    {"date": "2026-03-02", "imsak": "05:15", "iftar": "18:19"},
    {"date": "2026-03-03", "imsak": "05:14", "iftar": "18:19"},
    {"date": "2026-03-04", "imsak": "05:14", "iftar": "18:19"},
    {"date": "2026-03-05", "imsak": "05:13", "iftar": "18:19"},
    {"date": "2026-03-06", "imsak": "05:13", "iftar": "18:20"},
    {"date": "2026-03-07", "imsak": "05:12", "iftar": "18:20"},
    {"date": "2026-03-08", "imsak": "05:11", "iftar": "18:20"},
    {"date": "2026-03-09", "imsak": "05:11", "iftar": "18:20"},
    {"date": "2026-03-10", "imsak": "05:10", "iftar": "18:20"},
    {"date": "2026-03-11", "imsak": "05:10", "iftar": "18:20"},
    {"date": "2026-03-12", "imsak": "05:09", "iftar": "18:20"},
    {"date": "2026-03-13", "imsak": "05:08", "iftar": "18:20"},
    {"date": "2026-03-14", "imsak": "05:08", "iftar": "18:20"},
    {"date": "2026-03-15", "imsak": "05:07", "iftar": "18:21"},
    {"date": "2026-03-16", "imsak": "05:06", "iftar": "18:21"},
    {"date": "2026-03-17", "imsak": "05:06", "iftar": "18:21"},
    {"date": "2026-03-18", "imsak": "05:05", "iftar": "18:21"},
    {"date": "2026-03-19", "imsak": "05:04", "iftar": "18:21"},
]

schedule_map = {x["date"]: x for x in RAMADAN}


def hhmm_to_dt(date_str: str, hhmm: str) -> datetime:
    """Return timezone-aware datetime in TZ."""
    y, m, d = map(int, date_str.split("-"))
    hh, mm = map(int, hhmm.split(":"))
    naive = datetime(y, m, d, hh, mm, 0)
    return TZ.localize(naive)


def fmt_ddmm(date_str: str) -> str:
    y, m, d = map(int, date_str.split("-"))
    return f"{d:02d}/{m:02d}/{y}"


def friendly_message(kind: str, date_str: str, imsak: str, iftar: str) -> str:
    ddmm = fmt_ddmm(date_str)
    if kind == "sahur":
        return (
            f"🌙 <b>Mawar Group</b> — Alarm Sahur\n"
            f"🗓️ {ddmm} (Poipet)\n"
            f"⏰ 1 jam lagi imsak: <b>{imsak}</b>\n"
            f"🍽️ Yuk sahur dulu yaa, semoga puasanya lancar 🤍"
        )
    if kind == "imsak":
        return (
            f"🕌 <b>Mawar Group</b> — Waktu Imsak\n"
            f"🗓️ {ddmm} (Poipet)\n"
            f"⏱️ Imsak: <b>{imsak}</b>\n"
            f"✨ Siap-siap mulai puasa, semoga hari ini berkah 🤲"
        )
    # iftar
    return (
        f"🌙 <b>Mawar Group</b> — Waktu Berbuka\n"
        f"🗓️ {ddmm} (Poipet)\n"
        f"🥤 Berbuka: <b>{iftar}</b>\n"
        f"🤍 Selamat berbuka, semoga amal diterima. Jangan lupa minum dulu yaa 😊"
    )


async def send(kind: str, date_str: str):
    d = schedule_map.get(date_str)
    if not d:
        log.info("No schedule for %s", date_str)
        return
    text = friendly_message(kind, date_str, d["imsak"], d["iftar"])
    try:
        await bot.send_message(
            chat_id=TARGET_CHAT_ID,
            text=text,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        )
        log.info("Sent %s for %s", kind, date_str)
    except Exception as e:
        log.error("Send failed (%s %s): %s", kind, date_str, e)


def add_jobs_for_date(sched: AsyncIOScheduler, date_str: str):
    """Schedule sahur(-1h), imsak, iftar for a given date if time is in the future."""
    d = schedule_map.get(date_str)
    if not d:
        return

    now = datetime.now(TZ)

    imsak_dt = hhmm_to_dt(date_str, d["imsak"])
    iftar_dt = hhmm_to_dt(date_str, d["iftar"])
    sahur_dt = imsak_dt - timedelta(hours=1)

    jobs = [
        ("sahur", sahur_dt),
        ("imsak", imsak_dt),
        ("iftar", iftar_dt),
    ]

    for kind, when in jobs:
        if when <= now:
            continue
        sched.add_job(
            send,
            trigger=DateTrigger(run_date=when),
            args=[kind, date_str],
            id=f"{date_str}_{kind}",
            replace_existing=True,
            misfire_grace_time=600,  # 10 menit toleransi kalau Railway restart
        )


def schedule_from_today(sched: AsyncIOScheduler):
    """Schedule all remaining days from 'today' onward."""
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    remaining = [x for x in RAMADAN if x["date"] >= today]
    if not remaining:
        log.info("No remaining schedule from today=%s", today)
        return

    for x in remaining:
        add_jobs_for_date(sched, x["date"])

    log.info("Scheduled from %s to %s", remaining[0]["date"], remaining[-1]["date"])


async def boot_message():
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    d = schedule_map.get(today)
    if d:
        sahur = (hhmm_to_dt(today, d["imsak"]) - timedelta(hours=1)).strftime("%H:%M")
        text = (
            f"✅ Bot Alarm Ramadhan aktif (Poipet)\n"
            f"📌 Mulai dari: <b>{fmt_ddmm(today)}</b>\n"
            f"⏰ Sahur: <b>{sahur}</b> | Imsak: <b>{d['imsak']}</b> | Berbuka: <b>{d['iftar']}</b>\n"
            f"🤍 Siap broadcast untuk channel."
        )
    else:
        text = "✅ Bot aktif, tapi tidak ada jadwal untuk tanggal hari ini di data."
    await bot.send_message(TARGET_CHAT_ID, text, parse_mode=ParseMode.HTML)


async def main():
    sched = AsyncIOScheduler(timezone=TZ)
    schedule_from_today(sched)
    sched.start()
    await boot_message()

    # Keep alive
    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
