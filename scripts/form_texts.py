"""Contact form texts (EN/AR) and option lists, used by build.py. Values must match server/leadsvc.py."""

OPTS = {
 "org_type": [("asset_manager","Asset manager","مدير أصول"),("hedge_fund","Hedge fund","صندوق تحوّط"),("family_office","Family office","مكتب عائلي"),
              ("investment_fund","Investment fund","صندوق استثمار"),("bank_desk","Bank / trading desk","بنك / مكتب تداول"),("prop_trading","Proprietary trading firm","شركة تداول بأموالها الخاصة"),
              ("quant_research","Quant research unit","وحدة بحث كمّي"),("platform_broker","Platform / broker","منصة / وسيط"),("other","Other","أخرى")],
 "aum": [("lt50m","Under 50M","أقل من 50 مليون"),("50_250m","50M – 250M","50 – 250 مليون"),("250m_1b","250M – 1B","250 مليون – مليار"),
         ("1_5b","1B – 5B","1 – 5 مليارات"),("gt5b","Over 5B","أكثر من 5 مليارات"),("na","Not applicable","لا ينطبق")],
 "regulated": [("yes","Yes","نعم"),("in_progress","In progress","قيد الإجراء"),("no","No","لا")],
 "decision_role": [("decision_maker","I take the decision","أنا صاحب القرار"),("influencer","I recommend / evaluate","أوصي / أقيّم"),("researcher","I am researching options","أبحث في الخيارات")],
 "budget": [("lt25k","Under 25k","أقل من 25 ألفاً"),("25_100k","25k – 100k","25 – 100 ألف"),("100_250k","100k – 250k","100 – 250 ألفاً"),("gt250k","Over 250k","أكثر من 250 ألفاً"),("tbd","To be defined","لم يُحدَّد بعد")],
 "timeline": [("now","Immediately","فوراً"),("lt3m","Within 3 months","خلال 3 أشهر"),("3_6m","3 – 6 months","3 – 6 أشهر"),("gt6m","Over 6 months","أكثر من 6 أشهر"),("exploring","Just exploring","مجرد استكشاف")],
 "services": [("data_licensing","Data licensing","ترخيص البيانات"),("technology_licensing","Technology licensing","ترخيص التقنية"),("signal_production","Signal production","إنتاج الإشارات"),("technical_am","Technical asset management","إدارة الأصول الفنية")],
 "assets": [("equities","Equities","الأسهم"),("fx","FX","العملات"),("rates","Rates","أسعار الفائدة"),("commodities","Commodities","السلع"),("crypto","Crypto","العملات المشفّرة"),("derivatives","Derivatives","المشتقات")],
 "strategy_style": [("systematic","Systematic","منهجية"),("discretionary","Discretionary","تقديرية"),("mixed","Mixed","مختلطة")],
 "horizon": [("intraday","Intraday","خلال اليوم"),("days","Days","أيام"),("weeks","Weeks","أسابيع"),("months","Months","أشهر")],
 "history_years": [("none","No history yet","لا يوجد سجل بعد"),("lt1","Under 1 year","أقل من سنة"),("1_3","1 – 3 years","1 – 3 سنوات"),("3_5","3 – 5 years","3 – 5 سنوات"),("gt5","Over 5 years","أكثر من 5 سنوات")],
 "trades": [("none","None","لا يوجد"),("lt1k","Under 1,000","أقل من 1,000"),("1k_10k","1,000 – 10,000","1,000 – 10,000"),("10k_100k","10,000 – 100,000","10,000 – 100,000"),("gt100k","Over 100,000","أكثر من 100,000")],
 "data_format": [("csv_excel","CSV / Excel","CSV / Excel"),("fix_logs","FIX logs","سجلات FIX"),("oms_export","OMS / EMS export","تصدير من OMS / EMS"),("broker_statements","Broker statements","كشوف الوسيط"),("api","API","API"),("other","Other","أخرى"),("none","Not available yet","غير متوفر بعد")],
 "delivery": [("api","REST API","REST API"),("sftp_s3","SFTP / S3","SFTP / S3"),("cloud_share","Cloud data share","مشاركة بيانات سحابية"),("white_label","White-label","علامة بيضاء"),("on_prem","On-premise","نشر داخلي")],
 "infrastructure": [("oms_ems","OMS / EMS","OMS / EMS"),("fix","FIX connectivity","اتصال FIX"),("broker_api","Broker API","API الوسيط"),("in_house","In-house platform","منصة داخلية"),("none","None yet","لا يوجد بعد")],
 "security": [("nda","NDA","اتفاقية سرية"),("ddq","Due-diligence questionnaire","استبيان العناية الواجبة"),("on_prem","Data must stay on-premise","يجب أن تبقى البيانات داخلياً"),("gdpr","GDPR / data-protection terms","شروط حماية البيانات"),("none","No special requirement","لا متطلبات خاصة")],
}

F = {
 "en": dict(
  steps=["You","Organisation & budget","What you need","Data & technology"],
  name="Full name", email="Work email", company="Company", role="Job title", country="Country", website="Company website",
  org_type="Type of organisation", aum="Assets under management (USD)", regulated="Regulated entity?", regulator="Regulator and licence (if any)",
  decision_role="Your role in the decision", budget="Indicative annual budget (USD)", timeline="When do you want to start?",
  services="Which services interest you?", assets="Asset classes", markets="Markets / regions", strategy_style="Strategy style", horizon="Typical holding period",
  message="Tell us about your objectives", history_years="Trading history available", trades="Approximate number of trades", data_format="Format of your data",
  delivery="Preferred delivery", infrastructure="Execution infrastructure", security="Security and compliance requirements",
  professional="I confirm that I am acting on behalf of a professional or institutional investor.",
  consent="I agree that SignalSwarm uses these details only to assess and answer my enquiry. They are kept in SignalSwarm's internal systems, not sold or shared with third parties for their own purposes, and deleted on request to info@signalswarm.net.",
  choose="Select…", back="Back", next="Next", submit="Send enquiry", sending="Sending…", optional="optional", multi="choose any",
  ok_h="Thank you.", ok_p="Your enquiry has been received. Our team will review it and get back to you. Your reference:",
  err="Something went wrong. Please check the highlighted fields or write to us at", required="Please complete the required fields.",
  step_of="Step {n} of {t}", hp="Leave this field empty",
  ph_markets="e.g. US & EU equities, G10 FX", ph_message="Strategy, objectives, what you would like to achieve with us…", ph_regulator="e.g. DFSA, CONSOB, FCA, SEC"),
 "ar": dict(
  steps=["بياناتك","المؤسسة والميزانية","احتياجاتك","البيانات والتقنية"],
  name="الاسم الكامل", email="البريد الإلكتروني للعمل", company="الشركة", role="المسمى الوظيفي", country="الدولة", website="الموقع الإلكتروني للشركة",
  org_type="نوع المؤسسة", aum="الأصول المُدارة (بالدولار الأمريكي)", regulated="هل المؤسسة خاضعة للتنظيم؟", regulator="الجهة التنظيمية والترخيص (إن وُجد)",
  decision_role="دورك في القرار", budget="الميزانية السنوية التقديرية (بالدولار الأمريكي)", timeline="متى تريد البدء؟",
  services="ما الخدمات التي تهمّك؟", assets="فئات الأصول", markets="الأسواق / المناطق", strategy_style="أسلوب الاستراتيجية", horizon="فترة الاحتفاظ المعتادة",
  message="حدّثنا عن أهدافك", history_years="سجل التداول المتوفر", trades="العدد التقريبي للصفقات", data_format="صيغة بياناتك",
  delivery="طريقة التسليم المفضّلة", infrastructure="بنية التنفيذ", security="متطلبات الأمان والامتثال",
  professional="أؤكد أنني أتصرّف نيابةً عن مستثمر محترف أو مؤسسي.",
  consent="أوافق على أن تستخدم سيجنال سوارم هذه البيانات فقط لتقييم استفساري والرد عليه. تُحفظ في الأنظمة الداخلية لسيجنال سوارم، ولا تُباع ولا تُشارك مع أطراف ثالثة لأغراضها الخاصة، وتُحذف عند الطلب عبر info@signalswarm.net.",
  choose="اختر…", back="السابق", next="التالي", submit="إرسال الاستفسار", sending="جارٍ الإرسال…", optional="اختياري", multi="يمكن اختيار أكثر من خيار",
  ok_h="شكراً لك.", ok_p="تم استلام استفسارك. سيراجعه فريقنا ويتواصل معك. رقمك المرجعي:",
  err="حدث خطأ ما. يرجى مراجعة الحقول المحدّدة أو مراسلتنا على", required="يرجى إكمال الحقول المطلوبة.",
  step_of="الخطوة {n} من {t}", hp="اترك هذا الحقل فارغاً",
  ph_markets="مثال: أسهم الولايات المتحدة وأوروبا، عملات مجموعة العشر", ph_message="الاستراتيجية والأهداف وما تودّ تحقيقه معنا…", ph_regulator="مثال: DFSA، SCA، FCA، SEC"),
}

ENDPOINT = "https://forms.signalswarm.net/lead"
