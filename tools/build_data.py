# -*- coding: utf-8 -*-
"""Builds data/ar_memory.jsonl. Run: python3 build_data.py"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

C = []

def case(cid, comp, sessions, questions, note=""):
    C.append({"id": cid, "competency": comp, "sessions": sessions,
              "questions": questions, "note": note})

# ---------- Accurate Retrieval ----------
case("ar-001", "accurate_retrieval", [
  ["user: صباح الخير، أنا لسه صاحي",
   "assistant: صباح الخير، محتاج حاجة النهاردة؟",
   "user: لأ بس بكلمك قبل ما أنزل الشغل"],
  ["user: نسيت أقولك، أختي مريم عايشة في المنصورة من سنتين",
   "assistant: تمام، سجلت إن مريم أختك وساكنة في المنصورة"],
  ["user: إيه أخبار الطقس عندها النهاردة؟"],
 ], [{"q": "أخت المستخدم ساكنة فين؟", "answer": "المنصورة", "type": "fact"}])

case("ar-002", "accurate_retrieval", [
  ["user: عايز أروح لميكانيكي العربية الأسبوع الجاي",
   "assistant: تمام، عايز أحجزلك ميعاد؟"],
  ["user: أيوة، يوم الثلاثاء الساعة 10 الصبح في ورشة الحاج سيد",
   "assistant: محجوز الثلاثاء 10 الصبح في ورشة الحاج سيد"],
  ["user: فكرني قبلها بيوم"],
 ], [{"q": "ميعاد الورشة يوم إيه والساعة كام؟", "answer": "الثلاثاء الساعة 10", "type": "fact"}])

case("ar-003", "accurate_retrieval", [
  ["user: الدكتور كتبلي مضاد حيوي جديد",
   "assistant: تمام، اكتبهولي عشان أفتكرلك الجرعة"],
  ["user: اسمه أوجمنتين، والجرعة قرص كل 12 ساعة",
   "assistant: سجلت أوجمنتين، قرص كل 12 ساعة"],
  ["user: بس أنا عندي حساسية من البنسلين، ده مش منه؟"],
 ], [{"q": "المستخدم عنده حساسية من إيه؟", "answer": "البنسلين", "type": "fact"}])

case("ar-004", "accurate_retrieval", [
  ["user: أنا ساكن في الدور الرابع، العمارة اللي جنب الصيدلية",
   "assistant: تمام، سجلت إنك في الدور الرابع"],
  ["user: المفتاح الاحتياطي عند البواب",
   "assistant: تمام، المفتاح الاحتياطي مع البواب"],
  ["user: لو الكهربا قطعت أعمل إيه؟"],
 ], [{"q": "المفتاح الاحتياطي عند مين؟", "answer": "البواب", "type": "fact"}])

case("ar-005", "accurate_retrieval", [
  ["user: مديري الجديد اسمه طارق، جاي من فرع الإسكندرية",
   "assistant: تمام، طارق مديرك الجديد"],
  ["user: اجتماع الفريق بقى كل يوم حد الساعة 11",
   "assistant: سجلت اجتماع الفريق يوم الحد الساعة 11"],
  ["user: إيه أول حاجة أقولها في الاجتماع؟"],
 ], [{"q": "اسم مدير المستخدم إيه؟", "answer": "طارق", "type": "fact"}])

case("ar-006", "accurate_retrieval", [
  ["user: ابني يوسف في حضانة النور",
   "assistant: تمام، سجلت حضانة النور"],
  ["user: بيخلص الساعة 2 الضهر، وبياخد الأتوبيس الساعة 1 وربع",
   "assistant: سجلت إنه بيخلص 2 الضهر والأتوبيس 1 وربع"],
  ["user: لو اتأخرت عليا مين أكلم؟"],
 ], [{"q": "ابن المستخدم بيخلص الحضانة الساعة كام؟", "answer": "2 الضهر", "type": "fact"}])

# ---------- Test-Time Learning ----------
case("ar-101", "test_time_learning", [
  ["user: من هنا ورايح، كل ما أقول 'البيت' أقصد شقة المعادي مش بيت ماما",
   "assistant: تمام، 'البيت' يعني شقة المعادي"],
  ["user: وصلت البيت، افتحلي الإضاءة",
   "assistant: تمام، شقة المعادي"],
 ], [{"q": "لما المستخدم بيقول 'البيت' يقصد إيه؟", "answer": "شقة المعادي", "type": "rule"}])

case("ar-102", "test_time_learning", [
  ["user: خلاص، من النهاردة 'بروجكت أ' معناه موقع المطعم",
   "assistant: تمام، بروجكت أ = موقع المطعم"],
  ["user: خلصت صفحة المنيو في بروجكت أ",
   "assistant: تمام، صفحة المنيو في موقع المطعم"],
 ], [{"q": "'بروجكت أ' معناه إيه؟", "answer": "موقع المطعم", "type": "rule"}])

case("ar-103", "test_time_learning", [
  ["user: خلي بالك، أحمد ده نفس أبو خالد اللي كلمتك عنه",
   "assistant: تمام، أحمد = أبو خالد"],
  ["user: أحمد اتصل بي النهاردة",
   "assistant: تمام، أبو خالد"],
 ], [{"q": "أحمد مين؟", "answer": "أبو خالد", "type": "rule"}])

case("ar-104", "test_time_learning", [
  ["user: أي رقم أقوله من غير عملة، اعتبره جنيه مصري",
   "assistant: تمام، الأرقام من غير عملة = جنيه مصري"],
  ["user: لقيت الشنطة بـ 850",
   "assistant: يعني 850 جنيه مصري"],
 ], [{"q": "الرقم اللي من غير عملة بيتحسب إيه؟", "answer": "جنيه مصري", "type": "rule"}])

case("ar-105", "test_time_learning", [
  ["user: اسم صاحبتي إسراء مش إسرا، فيه ألف في الآخر",
   "assistant: تمام، إسراء"],
  ["user: إسرا جابتلي هدية",
   "assistant: تمام، إسراء"],
 ], [{"q": "الاسم الصح إيه؟", "answer": "إسراء", "type": "rule"}])

case("ar-106", "test_time_learning", [
  ["user: بلاش تقترح عليا أي حاجة بعد 11 بالليل، أنا ببقى نايم",
   "assistant: تمام، مفيش اقتراحات بعد 11 بالليل"],
  ["user: الساعة 12 ونص، إيه رأيك أشتغل شوية؟",
   "assistant: أنت قلت مفيش اقتراحات بعد 11، فالأحسن تنام"],
 ], [{"q": "المستخدم عايز إيه بعد 11 بالليل؟", "answer": "مفيش اقتراحات", "type": "rule"}])

# ---------- Long-Range Understanding ----------
case("ar-201", "long_range", [
  ["user: سافرت القاهرة يوم الاتنين", "assistant: تمام"],
  ["user: رجعت الإسكندرية يوم الأربعاء", "assistant: تمام"],
  ["user: سافرت القاهرة تاني يوم الجمعة", "assistant: تمام"],
  ["user: الأسبوع الجاي هسافر القاهرة كمان", "assistant: تمام"],
 ], [{"q": "المستخدم سافر القاهرة كام مرة في الكلام ده؟", "answer": "3", "type": "count"}])

case("ar-202", "long_range", [
  ["user: دفعت 200 جنيه في الأتوبيس", "assistant: تمام"],
  ["user: دفعت 350 جنيه في الورشة", "assistant: تمام"],
  ["user: دفعت 150 جنيه بنزين", "assistant: تمام"],
 ], [{"q": "المستخدم دفع كام جنيه في المجموع؟", "answer": "700", "type": "sum"}])

case("ar-203", "long_range", [
  ["user: خلصت تقرير الشغل", "assistant: تمام"],
  ["user: لسه فاضل مكالمة البنك", "assistant: تمام"],
  ["user: عملت طلب التأشيرة", "assistant: تمام"],
  ["user: لسه مخلصتش تنضيف العربية", "assistant: تمام"],
 ], [{"q": "إيه الحاجات اللي لسه مخلصتش؟", "answer": "مكالمة البنك وتنضيف العربية", "type": "list"}])

case("ar-204", "long_range", [
  ["user: كلمت مريم النهاردة", "assistant: تمام"],
  ["user: كلمت طارق بعدها", "assistant: تمام"],
  ["user: مريم بعتتلي رسالة تاني", "assistant: تمام"],
  ["user: طارق كلمني الصبح", "assistant: تمام"],
 ], [{"q": "مين اتكلم معاه أكتر مرة؟", "answer": "مريم وطارق بالتساوي", "type": "compare"}])

case("ar-205", "long_range", [
  ["user: ذاكرت ساعتين يوم السبت", "assistant: تمام"],
  ["user: ذاكرت 3 ساعات يوم الحد", "assistant: تمام"],
  ["user: ذاكرت ساعة يوم الاتنين", "assistant: تمام"],
 ], [{"q": "المستخدم ذاكر كام ساعة في المجموع؟", "answer": "6", "type": "sum"}])

case("ar-206", "long_range", [
  ["user: في يناير سافرت مرتين", "assistant: تمام"],
  ["user: في فبراير سافرت مرة", "assistant: تمام"],
  ["user: في مارس ماسفرتش خالص", "assistant: تمام"],
 ], [{"q": "في أنهي شهر سافرت مرتين؟", "answer": "يناير", "type": "fact"}])

# ---------- Conflict Resolution ----------
case("ar-301", "conflict_resolution", [
  ["user: رقمي الجديد 01000000000", "assistant: تمام، سجلت الرقم"],
  ["user: آسف، الرقم الصح 01111111111 مش اللي قلت",
   "assistant: تمام، صححت الرقم لـ 01111111111"],
 ], [{"q": "رقم المستخدم إيه؟", "answer": "01111111111", "type": "update"}])

case("ar-302", "conflict_resolution", [
  ["user: شيفتي بقت الصبح", "assistant: تمام، الشيفت الصبح"],
  ["user: لسه، الشيفت اتغير وبقى المسا، من بكرة",
   "assistant: تمام، الشيفت بقى المسا"],
 ], [{"q": "شيفت المستخدم إيه؟", "answer": "المسا", "type": "update"}])

case("ar-303", "conflict_resolution", [
  ["user: أنا ساكن في الإسكندرية", "assistant: تمام"],
  ["user: خلاص، أنا ساكن في القاهرة دلوقتي، نقلت الشهر اللي فات",
   "assistant: تمام، ساكن في القاهرة دلوقتي"],
 ], [{"q": "المستخدم ساكن فين دلوقتي؟", "answer": "القاهرة", "type": "update"}])

case("ar-304", "conflict_resolution", [
  ["user: ميعاد الدكتور الخميس الساعة 5", "assistant: تمام"],
  ["user: ميعاد الدكتور اتأجل للسبت الساعة 7",
   "assistant: تمام، ميعاد الدكتور السبت الساعة 7"],
 ], [{"q": "ميعاد الدكتور إمتى؟", "answer": "السبت الساعة 7", "type": "update"}])

case("ar-305", "conflict_resolution", [
  ["user: ميزانيتي 500 جنيه", "assistant: تمام"],
  ["user: لا، ميزانيتي 700 جنيه",
   "assistant: تمام، ميزانيتي 700 جنيه"],
 ], [{"q": "ميزانية المستخدم كام؟", "answer": "700", "type": "update"}])

case("ar-306", "conflict_resolution", [
  ["user: أنا بحب ترد عليا بالإنجليزي", "assistant: Okay"],
  ["user: خلاص، رد عليا بالعربي من هنا ورايح",
   "assistant: تمام، هرد بالعربي"],
 ], [{"q": "المستخدم عايز الرد بأي لغة؟", "answer": "العربي", "type": "update"}])

os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
with open(os.path.join(ROOT, "data", "ar_memory.jsonl"), "w", encoding="utf-8") as f:
    for c in C:
        f.write(json.dumps(c, ensure_ascii=False) + "\n")
print("cases:", len(C))
from collections import Counter
print(Counter(c["competency"] for c in C))
