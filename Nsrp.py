import discord
from discord.ext import commands
import json
from datetime import datetime, timedelta

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "data.json"

TASKS = {
    "D": [
        {"name": "Tarla Faresi Temizligi", "desc": "Koyun tarlalarini istila eden fareleri uzaklastir."},
        {"name": "Yasli Kadin Bahcesi", "desc": "Yasli bir koylunun bahcesindeki yabani otlari temizle."},
        {"name": "Kayip Kedi: Tora", "desc": "Koyun ileri gelenlerinden birinin kedisi yine kacti. Onu bul."},
        {"name": "Pazar Guvenligi", "desc": "Pazar yerinde cocuklarin taskinlik yapmasini engelle."},
        {"name": "Cop Toplama", "desc": "Koy cevresindeki ormanlik alanda cop ve atik topla."}
    ],
    "C": [
        {"name": "Tuccar Koruma", "desc": "Yakin koye giden bir tuccari yol boyunca koru."},
        {"name": "Koyler Arasi Mesaj", "desc": "Muhurlu bir mektubu komsu koye ulastir."},
        {"name": "Koy Sinirinda Devriye", "desc": "Koy sinirlarinda supheli bir hareket var mi, kontrol et."},
        {"name": "Kucuk Haydutlar", "desc": "Kervanlara dadanan amator hirsizlari etkisiz hale getir."},
        {"name": "Zehirli Bitki Temizligi", "desc": "Ormanda hizla yayilan zehirli bir bitki turu temizlenmeli."}
    ],
    "B": [
        {"name": "Kacak Ninja Takibi", "desc": "Sinif 3 kacak bir ninja, sinirlarimiza girmis olabilir. Izini sur."},
        {"name": "Casusluk Gorevi", "desc": "Dusman koyde bilgi topla, fark edilmeden geri don."},
        {"name": "Rehin Kurtarma", "desc": "Kacirilan bir diplomati kurtar ve koya getir."},
        {"name": "Sinir Baskini", "desc": "Dusman koyun gizli karakoluna baskin duzenle."},
        {"name": "Gozetleme Kulesi Kurulumu", "desc": "Yuksek riskli bolgede gozetleme noktasi olustur."}
    ],
    "A": [
        {"name": "Yuksek Duzey Kacak Ninja Yakalama", "desc": "Tehlikeli bir sinif A firariyi canli ya da olu getir."},
        {"name": "Saldiri Onleme", "desc": "Dusman koyun buyuk capli bir saldirisini onle."},
        {"name": "Buyuk Kervan Koruma", "desc": "Diplomatik bir kervani uzun yolda koru."},
        {"name": "Ic Isyan Bastirma", "desc": "Bagimsizlik ilan eden bir kucuk koye mudahale et."},
        {"name": "Gizli Bilgi Sizdiran Ninjayi Oldur", "desc": "Koy sirlarini sizdiran haini etkisiz hale getir."}
    ],
    "S": [
        {"name": "Buyuk Olcekli Savas Operasyonu", "desc": "Bir dusman ulkeye siz ve oradaki askeri usleri yok et."},
        {"name": "Kacak Ninja Imhasi", "desc": "Efsanevi bir kacagi oldur. Bircok kisinin olumune neden olmus."},
        {"name": "Koyun Korunmasi: Felaket Onleme", "desc": "Dogal afet ya da buyuk bir canavarin koyu yok etmesini engelle."},
        {"name": "Diplomatik Suikast", "desc": "Savas baslatacak dusman liderini gizlice oldur."},
        {"name": "Muhurlu Tehlikenin Korunmasi", "desc": "Antik bir muhurlu yaratigi uyanmadan durdur."}
    ]
}

XP_VALUES = {
    "D": 50,
    "C": 100,
    "B": 300,
    "A": 500,
    "S": 700,
}

RANKS = [
    (0, "Genin"),
    (500, "Chunin"),
    (1200, "Jonin"),
]

def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def get_rank(xp):
    rank = "Genin"
    for threshold, name in RANKS:
        if xp >= threshold:
            rank = name
    return rank

def get_accessible_ranks(xp):
    if xp < 500:
        return ["D"]
    elif xp < 1200:
        return ["D", "C"]
    else:
        return ["D", "C", "B", "A", "S"]

@bot.command(name="gorev-al")
async def gorev_al(ctx):
    data = load_data()
    user_id = str(ctx.author.id)

    if user_id not in data:
        data[user_id] = {
            "xp": 0,
            "tasks": [],
            "completed_tasks": 0,
            "last_task_time": None
        }

    user_data = data[user_id]
    user_xp = user_data.get("xp", 0)

    # 3 saat bekleme kontrolü
    if user_data.get("last_task_time"):
        last_time = datetime.fromisoformat(user_data["last_task_time"])
        elapsed = datetime.utcnow() - last_time
        if elapsed < timedelta(hours=3):
            remaining = timedelta(hours=3) - elapsed
            await ctx.send(f"{ctx.author.mention} Yeni görev alabilmek için {str(remaining).split('.')[0]} beklemelisin.")
            return

    accessible_ranks = get_accessible_ranks(user_xp)

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    await ctx.send(f"{ctx.author.mention}, hangi sınıf görev almak istersin? (D, C, B, A, S)\nKullanılabilir sınıflar: {', '.join(accessible_ranks)}")

    try:
        msg = await bot.wait_for('message', timeout=30.0, check=check)
        chosen_rank = msg.content.strip().upper()
    except:
        await ctx.send("Zaman aşımı oldu, görev alma işlemi iptal edildi.")
        return

    if chosen_rank not in accessible_ranks:
        await ctx.send(f"{chosen_rank} sınıfı görev şu an sana erişilebilir değil.")
        return

    import random
    task = random.choice(TASKS[chosen_rank])

    task_data = {
        "name": task["name"],
        "desc": task["desc"],
        "assigned_at": datetime.utcnow().isoformat(),
        "rank": chosen_rank
    }

    user_data["tasks"].append(task_data)
    user_data["last_task_time"] = datetime.utcnow().isoformat()
    save_data(data)

    await ctx.send(f"{ctx.author.mention} sana **{chosen_rank} sınıfı görev** verildi:\n**{task['name']}** - {task['desc']}")

@bot.command(name="gorevlerim")
async def gorevlerim(ctx):
    data = load_data()
    user_id = str(ctx.author.id)
    if user_id not in data or not data[user_id].get("tasks"):
        await ctx.send(f"{ctx.author.mention} aktif görevin yok.")
        return

    user_data = data[user_id]
    tasks = user_data["tasks"]
    user_xp = user_data.get("xp", 0)

    embed = discord.Embed(title=f"{ctx.author.name} - Aktif Görevler", color=discord.Color.blue())
    embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)
    embed.set_footer(text=f"Toplam XP: {user_xp} | Rütbe: {get_rank(user_xp)}")

    now = datetime.utcnow()
    for task in tasks:
        assigned_at = datetime.fromisoformat(task["assigned_at"])
        elapsed = now - assigned_at
        remaining = timedelta(hours=24) - elapsed
        remaining_str = "Süre doldu!" if remaining.total_seconds() < 0 else str(remaining).split('.')[0]

        embed.add_field(
            name=f"{task['name']} ({task['rank']})",
            value=f"{task['desc']}\nKalan süre: {remaining_str}",
            inline=False
        )
    await ctx.send(embed=embed)

@bot.command(name="profil")
async def profil(ctx):
    data = load_data()
    user_id = str(ctx.author.id)
    if user_id not in data:
        await ctx.send(f"{ctx.author.mention} profilin bulunamadı.")
        return

    user_data = data[user_id]
    xp = user_data.get("xp", 0)
    completed = user_data.get("completed_tasks", 0)
    rank = get_rank(xp)

    current_task = None
    if user_data.get("tasks"):
        current_task = user_data["tasks"][0]["name"]

    embed = discord.Embed(title=f"{ctx.author.name} - Profil", color=discord.Color.green())
    embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)
    embed.add_field(name="Rütbe", value=rank, inline=True)
    embed.add_field(name="XP", value=str(xp), inline=True)
    embed.add_field(name="Tamamlanan Görevler", value=str(completed), inline=True)
    embed.add_field(name="Şu anki görev", value=current_task or "Görev yok", inline=False)

    await ctx.send(embed=embed)

@bot.command(name="gorevi-tamamla")
@commands.has_any_role("👑 Sunucu Sahibi", "⚙️ Yönetici", "🛡️ Moderatör")
async def gorevi_tamamla(ctx, member: discord.Member = None):
    if member is None:
        await ctx.send(f"{ctx.author.mention} Lütfen görevi tamamlanacak kullanıcıyı etiketle.")
        return

    data = load_data()
    user_id = str(member.id)

    if user_id not in data or not data[user_id].get("tasks"):
        await ctx.send(f"{member.mention} aktif bir göreve sahip değil.")
        return

    task = data[user_id]["tasks"][0]
    rank = task.get("rank", "D")

    gained_xp = XP_VALUES.get(rank, 50)

    data[user_id]["xp"] = data[user_id].get("xp", 0) + gained_xp
    data[user_id]["tasks"] = []
    data[user_id]["completed_tasks"] = data[user_id].get("completed_tasks", 0) + 1

    save_data(data)

    new_rank = get_rank(data[user_id]["xp"])
    msg = f"{member.mention} görevi tamamladı ve {gained_xp} XP kazandı! Toplam XP: {data[user_id]['xp']} | Rütbe: {new_rank}"
    if new_rank == "Chunin":
        msg += "\n🎉 Tebrikler! Chunin exam'ına giriş sağlayabilirsiniz."
    elif new_rank == "Jonin":
        msg += "\n🔥 Tebrikler! Jonin rütbesine ulaştınız."

    await ctx.send(msg)

@gorevi_tamamla.error
async def gorevi_tamamla_error(ctx, error):
    if isinstance(error, commands.MissingAnyRole):
        await ctx.send(f"{ctx.author.mention} Bu komutu sadece 👑 Sunucu Sahibi, ⚙️ Yönetici veya 🛡️ Moderatör rolleri kullanabilir.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"{ctx.author.mention} Lütfen bir kullanıcıyı etiketle.")
    else:
        await ctx.send(f"Hata oluştu: {error}")

@bot.command(name="xpver")
@commands.has_role("👑 Sunucu Sahibi")
async def xpver(ctx, member: discord.Member = None, xp_amount: int = None):
    if member is None or xp_amount is None:
        await ctx.send(f"{ctx.author.mention} Lütfen bir kullanıcı ve XP miktarı belirt.")
        return

    if xp_amount < 0:
        await ctx.send(f"{ctx.author.mention} Negatif XP veremezsin.")
        return

    data = load_data()
    user_id = str(member.id)

    if user_id not in data:
        data[user_id] = {
            "xp": 0,
            "tasks": [],
            "completed_tasks": 0,
            "last_task_time": None
        }

    data[user_id]["xp"] = data[user_id].get("xp", 0) + xp_amount
    save_data(data)

    await update_rank_roles(member, data[user_id]["xp"])

    new_rank = get_rank(data[user_id]["xp"])
    await ctx.send(f"{ctx.author.mention} {member.mention}'e {xp_amount} XP verdi! Yeni toplam XP: {data[user_id]['xp']} | Rütbe: {new_rank}")

@xpver.error
async def xpver_error(ctx, error):
    if isinstance(error, commands.MissingRole):
        await ctx.send(f"{ctx.author.mention} Bu komutu sadece 👑 Sunucu Sahibi rolüne sahip kişiler kullanabilir.")
    else:
        await ctx.send(f"Hata oluştu: {error}")

# Yeni eklenen komut: xpsil
@bot.command(name="xpsil")
@commands.has_role("👑 Sunucu Sahibi")
async def xpsil(ctx, member: discord.Member = None, miktar: str = None):
    if member is None or miktar is None:
        await ctx.send(f"{ctx.author.mention} Lütfen bir kullanıcı ve silinecek XP miktarını belirt. (örn: !xpsil @kullanici 100 veya !xpsil @kullanici All)")
        return

    user_id = str(member.id)
    data = load_data()

    if user_id not in data:
        await ctx.send(f"{member.mention} kullanıcısının verisi bulunamadı.")
        return

    if miktar.lower() == "all":
        data[user_id]["xp"] = 0
        data[user_id]["tasks"] = []
        data[user_id]["completed_tasks"] = 0
        data[user_id]["last_task_time"] = None
        await ctx.send(f"{member.mention} kullanıcısının tüm XP ve görevleri silindi.")
    else:
        try:
            miktar_int = int(miktar)
            if miktar_int < 0:
                await ctx.send("Negatif XP silme işlemi yapılamaz.")
                return
            data[user_id]["xp"] = max(data[user_id].get("xp", 0) - miktar_int, 0)
            await ctx.send(f"{member.mention} kullanıcısından {miktar_int} XP silindi. Kalan XP: {data[user_id]['xp']}")
        except ValueError:
            await ctx.send("Geçersiz miktar girdiniz. Bir sayı veya 'All' yazmalısınız.")
            return

    save_data(data)
    await update_rank_roles(member, data[user_id]["xp"])

async def update_rank_roles(member, xp):
    guild = member.guild

    role_genin = discord.utils.get(guild.roles, name="Genin")
    role_chunin = discord.utils.get(guild.roles, name="Chunin")
    role_jonin = discord.utils.get(guild.roles, name="Jonin")

    # Mevcut rütbeleri kaldır
    roles_to_remove = [r for r in [role_genin, role_chunin, role_jonin] if r in member.roles]
    if roles_to_remove:
        await member.remove_roles(*roles_to_remove)

    # XP'ye göre rütbe ver
    if xp >= 1200 and role_jonin:
        await member.add_roles(role_jonin)
    elif xp >= 500 and role_chunin:
        await member.add_roles(role_chunin)
    elif role_genin:
        await member.add_roles(role_genin)

bot.run('MTM4NDEzNzQyNzE0ODM0NTM3NA.GtEEUJ.bGAEEHXtssAuJ9s_m_b3Et7aEy7eASU06VPLj4')
