#!/usr/bin/env python3
"""Build index.html (EN) and ar/index.html (AR, RTL) from one template.

Usage: python3 scripts/build.py   (run from the repository root)
Edit the texts in EN / AR below; structure and graphics are shared.
"""
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://signalswarm.net"

# ---------------------------------------------------------------- icons ----
ICON = {
 "data": '<ellipse cx="24" cy="11" rx="15" ry="5.5"/><path d="M9 11v13c0 3 6.7 5.5 15 5.5s15-2.5 15-5.5V11"/><path d="M9 24v13c0 3 6.7 5.5 15 5.5s15-2.5 15-5.5V24"/><path d="M17 34l5-5 4 3 6-7" class="ac"/>',
 "tech": '<rect x="10" y="10" width="28" height="28" rx="5"/><rect x="18" y="18" width="12" height="12" rx="2" class="ac"/><path d="M18 4v6M30 4v6M18 38v6M30 38v6M4 18h6M4 30h6M38 18h6M38 30h6"/>',
 "signal": '<path d="M4 34l8-9 7 5 9-15 7 8 9-13"/><circle cx="28" cy="15" r="3" class="ac"/><circle cx="44" cy="10" r="3" class="ac"/><path d="M4 42h40" opacity=".4"/>',
 "am": '<path d="M24 4l16 6v11c0 10.5-6.8 18.6-16 23-9.2-4.4-16-12.5-16-23V10z"/><path d="M16 26l6 6 10-12" class="ac"/>',
 "ingest": '<path d="M24 6v22M15 19l9 9 9-9"/><path d="M8 32v6a4 4 0 004 4h24a4 4 0 004-4v-6" class="ac"/>',
 "analyse": '<circle cx="21" cy="21" r="12"/><path d="M30 30l11 11"/><path d="M15 24l4-5 4 3 4-6" class="ac"/>',
 "optimise": '<path d="M8 40V28M18 40V18M28 40V24M38 40V8"/><path d="M6 20l10-8 10 6 14-12" class="ac"/>',
 "deliver": '<path d="M6 24h28M26 15l9 9-9 9"/><rect x="36" y="10" width="6" height="28" rx="2" class="ac"/>',
 "execute": '<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="9"/><circle cx="24" cy="24" r="2.5" class="ac"/><path d="M24 3v8M24 37v8M3 24h8M37 24h8"/>',
}
def icon(k, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 48 48" aria-hidden="true">{ICON[k]}</svg>'

# Hero chart: synthetic illustration, not a track record (labelled as such).
HERO_CHART = '''<svg class="hero-chart" viewBox="0 0 600 300" aria-hidden="true" preserveAspectRatio="none">
<defs><linearGradient id="hg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2fd3bd" stop-opacity=".35"/><stop offset="1" stop-color="#2fd3bd" stop-opacity="0"/></linearGradient></defs>
<g stroke="rgba(255,255,255,.06)"><path d="M0 60H600M0 120H600M0 180H600M0 240H600"/></g>
<path d="M0 250 40 238 80 244 120 214 160 222 200 190 240 200 280 168 320 176 360 140 400 150 440 118 480 126 520 92 560 98 600 64V300H0Z" fill="url(#hg)"/>
<path d="M0 250 40 238 80 244 120 214 160 222 200 190 240 200 280 168 320 176 360 140 400 150 440 118 480 126 520 92 560 98 600 64" fill="none" stroke="#2fd3bd" stroke-width="3"/>
<path d="M0 262 40 266 80 254 120 270 160 258 200 266 240 250 280 262 320 246 360 258 400 244 440 252 480 238 520 250 560 236 600 244" fill="none" stroke="#4f8cff" stroke-width="2" stroke-dasharray="6 6" opacity=".7"/>
<g fill="#070d1a" stroke="#2fd3bd" stroke-width="3"><circle cx="200" cy="190" r="6"/><circle cx="360" cy="140" r="6"/><circle cx="520" cy="92" r="6"/></g>
</svg>'''

# ----------------------------------------------------------------- texts ---
EN = dict(
 lang="en", dir="ltr", locale="en_US", alt_locale="ar_AR", path="", other="ar/", other_label="العربية", other_lang="ar",
 bootstrap="bootstrap.min.css",
 font="family=Inter:wght@400;600;700",
 title="SignalSwarm | Signal Data Licensing, Signal Production & Technical Execution",
 desc="SignalSwarm licenses trading-signal data and analytics technology, produces optimised signals from trading history and supports asset managers with technical, systematic execution. Multi-asset, multi-market, market neutral.",
 og_title="SignalSwarm | Signal Data, Signal Production & Technical Execution",
 og_desc="Data licensing, technology licensing, signal production and technical asset-management support for professional investors. Multi-asset, multi-market, market neutral.",
 og_alt="SignalSwarm logo with the tagline: trading signal analytics, performance enhancement and managed execution for institutional investors.",
 nav=[("offer","Offer"),("process","How we work"),("licensing","Licensing"),("technology","Technology"),("faq","FAQ"),("contact","Contact")],
 eyebrow="Data · Signals · Execution",
 h1="Your trading history,<br><span class=\"grad\">licensed, refined and executed.</span>",
 lead="SignalSwarm turns trading records into measurable edge. We license signal datasets and our analytics engine, produce optimised signals from your own track record, and support asset managers with disciplined technical execution. Multi-asset, multi-market, market neutral.",
 cta1="Discuss a pilot", cta2="Explore the offer",
 chart_caption="Illustrative only: not a track record.",
 stats=[("4","lines of service"),("5+","asset classes"),("24/5","global sessions"),("PIT","point-in-time data")],
 offer_eye="What we offer", offer_h="Four ways to work with us",
 offer_sub="Each line can be bought on its own or combined. All of them run on the same proprietary engine and the same audited data.",
 offers=[
  ("data","Data licensing","Licence our signal and analytics datasets for research and production.",
   ["Point-in-time, timestamped signal histories with no look-ahead","Contributor and idea-level analytics from our alpha-capture pipeline","Data dictionary, methodology notes and sample files for evaluation","Delivery by REST API, SFTP/S3 or cloud data share"],
   "Quant research units, funds and data teams"),
  ("tech","Technology licensing","Run the SignalSwarm analytics engine on your own data, as a service or white-label.",
   ["Trading-history analysis as a service: where your edge is made and lost","Signal-quality scoring, alpha-decay and regime diagnostics","API access or white-label deployment for platforms and brokers","Your data stays yours, under NDA and segregated per client"],
   "Trading desks, platforms and technology partners"),
  ("signal","Signal production","Forward signals rebuilt and optimised from historical performance.",
   ["Custom signals derived from your track record and constraints","Standard multi-asset, market-neutral signal feeds","Walk-forward and out-of-sample validation before go-live","Live monitoring of hit rate, IC decay, turnover and drawdown"],
   "Portfolio managers and systematic strategies"),
  ("am","Technical asset management","Systematic execution and overlay support for asset managers.",
   ["Rules-based execution of technical signals with risk limits","Market-neutral overlays sized to your mandate","Transaction-cost analysis and full execution audit trail","Discretion stays with you or a licensed partner"],
   "Asset managers, family offices and investment funds"),
 ],
 for_label="Best for:",
 flow_eye="The engine", flow_h="From raw trades to executable signals",
 flow=[("ingest","Ingest","Trades, ideas and signals of any format, timestamped on arrival."),
       ("analyse","Analyse","Quality, consistency, decay and regime sensitivity of every source."),
       ("optimise","Optimise","Rebuild the edge into weighted, risk-controlled forward signals."),
       ("deliver","Deliver","Data feeds, API or white-label, on your schedule."),
       ("execute","Execute","Disciplined technical execution with full transparency.")],
 proc_eye="How we work", proc_h="A measured path to production",
 proc_sub="We prove value on your own data before anything goes live.",
 process=[("Assess","NDA, your due-diligence questionnaire, scope and a first look at your data, signals or trading history."),
          ("Backtest","Point-in-time analysis and out-of-sample tests, with a written report."),
          ("Pilot","Paper or small-size live run against agreed metrics and limits."),
          ("Production","Licensed delivery or execution, monitored and reported continuously.")],
 lic_eye="Licensing", lic_h="Licences that grow with you",
 lic_sub="Commercial terms are agreed per engagement: fixed fee, usage-based or performance-linked.",
 lic=[("Evaluation","Sample data and a scoped backtest on your history.",["Sample or aged data and data dictionary","Methodology notes","Time-limited, internal use"]),
      ("Research","Full history for internal research and model building.",["Complete point-in-time history","Periodic updates","No production trading"]),
      ("Production","Live signals and data for trading use.",["Live feed or API","Service levels and monitoring","Use in live portfolios"]),
      ("Enterprise & white-label","Our engine and data inside your product.",["White-label or on-premise","Redistribution rights by agreement","Dedicated support"])],
 lic_feat=2,
 tech_eye="Technology", tech_h="Proprietary, built over years.",
 tech_p="Our platform was developed in-house and tested across instruments and market conditions. It ingests trading history of any kind and returns a structured view of the edge behind it, then rebuilds that edge into optimised signals for the future.",
 tiles=[("Multi-asset","Equities, FX, rates, commodities, crypto"),("Multi-market","Global venues and sessions"),("Neutral","Market-neutral approach"),("Agnostic","Independent of asset class")],
 trust_h="Built to be audited",
 trust=[("Point-in-time","Every record stored as it was known at the time. No look-ahead, no survivorship bias."),
        ("Out-of-sample","Walk-forward validation before any signal is offered live."),
        ("Confidential","Client data under NDA, segregated and never used for other clients."),
        ("Traceable","Full audit trail from idea to execution, with transaction-cost analysis.")],
 alpha_eye="Alpha capture", alpha_h="Every idea, timestamped and measured.",
 alpha_p="We capture trade ideas from brokers, portfolio managers, traders and internal research, log them at the moment of submission and track them against the market. Contributors are scored on what they actually deliver, and the best ideas are aggregated into systematic, market-neutral signals ready for execution.",
 alpha=[("Idea ingestion","Structured capture of direction, conviction, horizon, entry and target, across any asset class."),
        ("Contributor scoring","Hit rate, payoff ratio, risk-adjusted return and consistency, benchmarked and ranked."),
        ("Alpha decay","How fast each source loses its edge after publication, to set holding periods and execution urgency."),
        ("Signal aggregation","Weighted combination of independent sources into beta-neutral portfolios with controlled factor exposure.")],
 cl_eye="Who we work with", cl_h="Built for professional investors",
 clients=[("Asset managers","Signal overlays and technical execution for existing mandates."),
          ("Family offices","Independent analysis of managers and strategies, and systematic sleeves."),
          ("Investment funds","Licensed signals and data to diversify sources of return."),
          ("Trading desks","Performance diagnostics on desk history and execution quality."),
          ("Quant research units","Point-in-time datasets and analytics for model research.")],
 faq_eye="FAQ", faq_h="Questions we often hear",
 faq=[("What data do you need from us to start?","A trade or signal history with timestamps, instruments, direction and size is enough for a first assessment. Everything is covered by an NDA before we receive it."),
      ("Do you use our data for other clients?","No. Client data is segregated, used only for your engagement and returned or deleted at the end of it, as agreed in the contract."),
      ("How are the signals validated?","With point-in-time data, walk-forward testing and out-of-sample periods. Results are delivered in a written report before any pilot."),
      ("How are the datasets delivered?","By REST API, SFTP or S3, or a cloud data share. Formats and schedules are agreed in the licence."),
      ("Do you manage client money?","No. SignalSwarm provides technology, data and signals. Where an activity requires a licence, it is carried out by or with appropriately licensed partners."),
      ("Who owns signals built on our history?","Ownership and exclusivity are set in the contract. Signals built only on your data are not offered to other clients."),
      ("Can we try before committing?","Yes. The evaluation licence uses sample or aged data and a scoped backtest on your own history."),
      ("Which markets do you cover?","Equities, FX, rates, commodities and crypto, across global venues and sessions.")],
 ct_eye="Contact", ct_h="Let's talk.",
 ct_p="Tell us about your strategy and your data. We are open to data-licensing and technology partnerships, distribution agreements and pilot engagements.",
 ct_topics=["Data licensing","Technology partnership","Signal pilot","Execution support"],
 company="SignalSwarm Information Technology L.L.C.",
 address="Al Gurg Tower 3, Office 383-0<br>22 6C St, Riggat Al Buteen, Deira<br>Dubai, United Arab Emirates",
 licence="Dubai Commercial Registration &amp; Trade Licence No. 1882094",
 disclaimer="For professional and institutional investors only. Information on this website does not constitute investment advice or an offer of financial services. Past performance is not a reliable indicator of future results; backtested and simulated results are hypothetical.",
 back_top="Back to top",
)

AR = dict(
 lang="ar", dir="rtl", locale="ar_AR", alt_locale="en_US", path="ar/", other="../", other_label="English", other_lang="en",
 bootstrap="bootstrap.rtl.min.css",
 font="family=IBM+Plex+Sans+Arabic:wght@400;600;700&family=Inter:wght@400;600;700",
 title="سيجنال سوارم | ترخيص بيانات الإشارات وإنتاج الإشارات والتنفيذ الفني",
 desc="تمنح سيجنال سوارم تراخيص بيانات إشارات التداول وتقنية التحليل، وتنتج إشارات محسّنة انطلاقاً من سجل التداول، وتدعم مديري الأصول بتنفيذ فني منهجي. متعدد الأصول، متعدد الأسواق، محايد للسوق.",
 og_title="سيجنال سوارم | بيانات الإشارات وإنتاجها والتنفيذ الفني",
 og_desc="ترخيص البيانات وترخيص التقنية وإنتاج الإشارات ودعم فني لإدارة الأصول للمستثمرين المحترفين. متعدد الأصول، متعدد الأسواق، محايد للسوق.",
 og_alt="شعار سيجنال سوارم مع العبارة: تحليلات إشارات التداول وتحسين الأداء والتنفيذ المُدار للمستثمرين المؤسسيين.",
 nav=[("offer","العرض"),("process","منهجية العمل"),("licensing","التراخيص"),("technology","التقنية"),("faq","الأسئلة الشائعة"),("contact","تواصل معنا")],
 eyebrow="بيانات · إشارات · تنفيذ",
 h1="سجل تداولك،<br><span class=\"grad\">مرخَّص ومحسَّن ومُنفَّذ.</span>",
 lead="تحوّل سيجنال سوارم سجلات التداول إلى ميزة قابلة للقياس. نمنح تراخيص لمجموعات بيانات الإشارات ولمحرّك التحليل الخاص بنا، وننتج إشارات محسّنة انطلاقاً من سجل أدائك، وندعم مديري الأصول بتنفيذ فني منضبط. متعدد الأصول، متعدد الأسواق، محايد للسوق.",
 cta1="ناقش معنا مشروعاً تجريبياً", cta2="استكشف العرض",
 chart_caption="رسم توضيحي فقط: ليس سجل أداء.",
 stats=[("4","خطوط خدمة"),("+5","فئات أصول"),("24/5","جلسات عالمية"),("PIT","بيانات بتوقيتها الأصلي")],
 offer_eye="ما نقدّمه", offer_h="أربع طرق للعمل معنا",
 offer_sub="يمكن الحصول على كل خط بمفرده أو بالجمع بينها. وتعمل جميعها على المحرّك الخاص نفسه وعلى البيانات المدقّقة نفسها.",
 offers=[
  ("data","ترخيص البيانات","احصل على ترخيص لمجموعات بيانات الإشارات والتحليلات الخاصة بنا للبحث والإنتاج.",
   ["سجلات إشارات موثّقة زمنياً بتوقيتها الأصلي ودون أي تحيّز للنظر المسبق","تحليلات على مستوى المساهمين والأفكار من منظومة التقاط ألفا","قاموس بيانات وملاحظات منهجية وملفات عيّنة للتقييم","التسليم عبر REST API أو SFTP/S3 أو مشاركة بيانات سحابية"],
   "وحدات البحث الكمّي والصناديق وفرق البيانات"),
  ("tech","ترخيص التقنية","شغّل محرّك تحليل سيجنال سوارم على بياناتك، كخدمة أو بعلامتك التجارية.",
   ["تحليل سجل التداول كخدمة: أين تُصنع ميزتك وأين تُفقد","تقييم جودة الإشارات وتلاشي ألفا وتشخيص أنظمة السوق","وصول عبر API أو نشر بعلامتك التجارية للمنصات والوسطاء","بياناتك تبقى ملكك، بموجب اتفاقية سرية ومعزولة لكل عميل"],
   "مكاتب التداول والمنصات والشركاء التقنيون"),
  ("signal","إنتاج الإشارات","إشارات مستقبلية يُعاد بناؤها وتحسينها انطلاقاً من الأداء التاريخي.",
   ["إشارات مخصّصة مستمدة من سجل أدائك وقيودك","تدفقات إشارات قياسية متعددة الأصول ومحايدة للسوق","تحقق متقدّم زمنياً وخارج العيّنة قبل التشغيل الفعلي","مراقبة حيّة لنسبة الإصابة وتلاشي معامل المعلومات والدوران والتراجع"],
   "مديرو المحافظ والاستراتيجيات المنهجية"),
  ("am","إدارة الأصول الفنية","دعم التنفيذ المنهجي والتغطية الإضافية لمديري الأصول.",
   ["تنفيذ قائم على القواعد للإشارات الفنية ضمن حدود مخاطر","طبقات إضافية محايدة للسوق بحجم يناسب تفويضك","تحليل تكاليف المعاملات وسجل تدقيق كامل للتنفيذ","تبقى صلاحية القرار لديك أو لدى شريك مرخّص"],
   "مديرو الأصول والمكاتب العائلية وصناديق الاستثمار"),
 ],
 for_label="الأنسب لـ:",
 flow_eye="المحرّك", flow_h="من الصفقات الخام إلى إشارات قابلة للتنفيذ",
 flow=[("ingest","الاستقبال","صفقات وأفكار وإشارات بأي صيغة، موثّقة زمنياً عند وصولها."),
       ("analyse","التحليل","جودة كل مصدر واتساقه وتلاشيه وحساسيته لأنظمة السوق."),
       ("optimise","التحسين","إعادة بناء الميزة في إشارات مستقبلية مرجّحة ومضبوطة المخاطر."),
       ("deliver","التسليم","تدفقات بيانات أو API أو حل بعلامتك التجارية، وفق جدولك."),
       ("execute","التنفيذ","تنفيذ فني منضبط بشفافية كاملة.")],
 proc_eye="منهجية العمل", proc_h="مسار مدروس نحو الإنتاج",
 proc_sub="نثبت القيمة على بياناتك قبل أي تشغيل فعلي.",
 process=[("التقييم","اتفاقية سرية والرد على استبيان العناية الواجبة لديك وتحديد النطاق ونظرة أولى على بياناتك أو إشاراتك أو سجل تداولك."),
          ("الاختبار التاريخي","تحليل بالبيانات بتوقيتها الأصلي واختبارات خارج العيّنة، مع تقرير مكتوب."),
          ("المرحلة التجريبية","تشغيل ورقي أو بحجم صغير وفق مقاييس وحدود متفق عليها."),
          ("الإنتاج","تسليم مرخّص أو تنفيذ، مع مراقبة وتقارير مستمرة.")],
 lic_eye="التراخيص", lic_h="تراخيص تنمو معك",
 lic_sub="تُحدَّد الشروط التجارية لكل مشروع: رسوم ثابتة أو حسب الاستخدام أو مرتبطة بالأداء.",
 lic=[("التقييم","بيانات عيّنة واختبار تاريخي محدد النطاق على سجلك.",["بيانات عيّنة أو بيانات قديمة وقاموس بيانات","ملاحظات منهجية","لمدة محدودة وللاستخدام الداخلي"]),
      ("البحث","السجل الكامل للبحث الداخلي وبناء النماذج.",["سجل كامل بتوقيته الأصلي","تحديثات دورية","دون تداول فعلي"]),
      ("الإنتاج","إشارات وبيانات حيّة للاستخدام في التداول.",["تدفق حيّ أو API","مستويات خدمة ومراقبة","الاستخدام في محافظ فعلية"]),
      ("المؤسسات والعلامة البيضاء","محرّكنا وبياناتنا داخل منتجك.",["علامة بيضاء أو نشر داخلي","حقوق إعادة التوزيع باتفاق","دعم مخصّص"])],
 lic_feat=2,
 tech_eye="التقنية", tech_h="تقنية خاصة، بُنيت على مدى سنوات.",
 tech_p="طُوّرت منصتنا داخلياً واختُبرت عبر مختلف الأدوات وظروف السوق. تستقبل سجلات التداول بجميع أنواعها وتقدّم رؤية منظّمة للميزة الكامنة وراءها، ثم تعيد بناء تلك الميزة في إشارات محسّنة للمستقبل.",
 tiles=[("متعدد الأصول","الأسهم والعملات والفائدة والسلع والعملات المشفّرة"),("متعدد الأسواق","منصات وجلسات عالمية"),("محايد","نهج محايد للسوق"),("مستقل","مستقل عن فئة الأصول")],
 trust_h="مصمَّم ليخضع للتدقيق",
 trust=[("بتوقيتها الأصلي","يُحفظ كل سجل كما كان معروفاً في وقته. لا نظر مسبق ولا تحيّز للبقاء."),
        ("خارج العيّنة","تحقق متقدّم زمنياً قبل عرض أي إشارة للتشغيل الفعلي."),
        ("السرية","بيانات العملاء بموجب اتفاقية سرية، معزولة ولا تُستخدم لعملاء آخرين."),
        ("قابلية التتبع","سجل تدقيق كامل من الفكرة إلى التنفيذ، مع تحليل تكاليف المعاملات.")],
 alpha_eye="التقاط ألفا", alpha_h="كل فكرة موثّقة زمنياً ومقيسة.",
 alpha_p="نلتقط أفكار التداول من الوسطاء ومديري المحافظ والمتداولين وفرق البحث الداخلية، ونسجّلها لحظة تقديمها ونتابعها مقابل السوق. يُقيَّم المساهمون على أساس ما يحققونه فعلياً، وتُجمَّع أفضل الأفكار في إشارات منهجية محايدة للسوق جاهزة للتنفيذ.",
 alpha=[("استقبال الأفكار","تسجيل منظّم للاتجاه ودرجة القناعة والأفق الزمني ونقطة الدخول والهدف، عبر أي فئة أصول."),
        ("تقييم المساهمين","نسبة الإصابة ونسبة العائد إلى الخسارة والعائد المعدّل بالمخاطر والاتساق، مع المقارنة والترتيب."),
        ("تلاشي ألفا","مدى سرعة فقدان كل مصدر لميزته بعد النشر، لتحديد فترات الاحتفاظ وأولوية التنفيذ."),
        ("تجميع الإشارات","دمج مرجّح لمصادر مستقلة في محافظ محايدة لبيتا مع ضبط التعرّض للعوامل.")],
 cl_eye="عملاؤنا", cl_h="مصممة للمستثمرين المحترفين",
 clients=[("مديرو الأصول","طبقات إشارات إضافية وتنفيذ فني للتفويضات القائمة."),
          ("المكاتب العائلية","تحليل مستقل للمديرين والاستراتيجيات، ومحافظ فرعية منهجية."),
          ("صناديق الاستثمار","إشارات وبيانات مرخّصة لتنويع مصادر العائد."),
          ("مكاتب التداول","تشخيص الأداء على سجل المكتب وجودة التنفيذ."),
          ("وحدات البحث الكمّي","مجموعات بيانات بتوقيتها الأصلي وتحليلات لأبحاث النماذج.")],
 faq_eye="الأسئلة الشائعة", faq_h="أسئلة نسمعها كثيراً",
 faq=[("ما البيانات التي تحتاجونها منا للبدء؟","يكفي سجل صفقات أو إشارات يتضمن التوقيت والأداة والاتجاه والحجم لإجراء تقييم أولي. ويُغطّى كل ذلك باتفاقية سرية قبل استلامه."),
      ("هل تستخدمون بياناتنا لعملاء آخرين؟","لا. بيانات العملاء معزولة، وتُستخدم لمشروعك فقط، وتُعاد أو تُحذف في نهايته وفق ما ينص عليه العقد."),
      ("كيف يتم التحقق من الإشارات؟","ببيانات بتوقيتها الأصلي واختبارات متقدّمة زمنياً وفترات خارج العيّنة. وتُسلَّم النتائج في تقرير مكتوب قبل أي مرحلة تجريبية."),
      ("كيف تُسلَّم مجموعات البيانات؟","عبر REST API أو SFTP أو S3، أو مشاركة بيانات سحابية. وتُحدَّد الصيغ والجداول في الترخيص."),
      ("هل تديرون أموال العملاء؟","لا. تقدّم سيجنال سوارم التقنية والبيانات والإشارات. وحيثما يتطلب نشاط ما ترخيصاً، يُنفَّذ من قِبل شركاء مرخّصين أو بالتعاون معهم."),
      ("لمن تعود ملكية الإشارات المبنية على سجلنا؟","تُحدَّد الملكية والحصرية في العقد. ولا تُعرض الإشارات المبنية على بياناتك وحدها على عملاء آخرين."),
      ("هل يمكننا التجربة قبل الالتزام؟","نعم. يعتمد ترخيص التقييم على بيانات عيّنة أو بيانات قديمة واختبار تاريخي محدد النطاق على سجلك."),
      ("ما الأسواق التي تغطونها؟","الأسهم والعملات وأسعار الفائدة والسلع والعملات المشفّرة، عبر منصات وجلسات عالمية.")],
 ct_eye="تواصل معنا", ct_h="لنتحدث.",
 ct_p="أخبرنا عن استراتيجيتك وبياناتك. نرحّب بشراكات ترخيص البيانات والتقنية واتفاقيات التوزيع والمشاريع التجريبية.",
 ct_topics=["ترخيص البيانات","شراكة تقنية","مشروع إشارات تجريبي","دعم التنفيذ"],
 company="سيجنال سوارم لتقنية المعلومات ش.ذ.م.م",
 address="برج القرق 3، مكتب 383-0<br>شارع 22 6C، رقة البطين، ديرة<br>دبي، الإمارات العربية المتحدة",
 licence="رقم السجل التجاري والرخصة التجارية في دبي: 1882094",
 disclaimer="للمستثمرين المحترفين والمؤسسيين فقط. المعلومات الواردة في هذا الموقع لا تُعد نصيحة استثمارية ولا عرضاً لخدمات مالية. الأداء السابق ليس مؤشراً موثوقاً على النتائج المستقبلية، ونتائج الاختبارات التاريخية والمحاكاة افتراضية.",
 back_top="العودة إلى الأعلى",
)


# ------------------------------------------------------------ contact form --
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from form_texts import OPTS, F, ENDPOINT

def lead_form(lang):
    e = escape; f = F[lang]; i = 1 if lang == "en" else 2
    opt = lambda k: "".join(f'<option value="{v}">{o[i]}</option>' for o in OPTS[k] for v in [o[0]])
    def sel(k, req=True):
        r = " required" if req else ""
        star = "" if req else f' <small>({f["optional"]})</small>'
        return f'<div class="fld"><label for="f-{k}">{f[k]}{star}</label><select id="f-{k}" name="{k}"{r}><option value="">{f["choose"]}</option>{opt(k)}</select></div>'
    def txt(k, typ="text", req=True, ac="", ph=""):
        r = " required" if req else ""
        star = "" if req else f' <small>({f["optional"]})</small>'
        a = f' autocomplete="{ac}"' if ac else ""
        pl = f' placeholder="{e(ph)}"' if ph else ""
        d = ' dir="ltr"' if typ in ("email", "url") else ""
        return f'<div class="fld"><label for="f-{k}">{f[k]}{star}</label><input id="f-{k}" name="{k}" type="{typ}"{r}{a}{pl}{d} maxlength="160"></div>'
    def chips(k):
        c = "".join(f'<label class="chip"><input type="checkbox" name="{k}" value="{o[0]}"><span>{o[i]}</span></label>' for o in OPTS[k])
        return f'<fieldset class="fld"><legend>{f[k]} <small>({f["multi"]})</small></legend><div class="chips">{c}</div></fieldset>'
    def radios(k):
        c = "".join(f'<label class="chip"><input type="radio" name="{k}" value="{o[0]}" required><span>{o[i]}</span></label>' for o in OPTS[k])
        return f'<fieldset class="fld"><legend>{f[k]}</legend><div class="chips">{c}</div></fieldset>'
    st = f["steps"]
    prog = "".join(f'<li data-s="{n}"><span dir="ltr">{n+1}</span><em>{t}</em></li>' for n, t in enumerate(st))
    s1 = txt("name", ac="name") + txt("email", "email", ac="email") + txt("company", ac="organization") + txt("role", req=False, ac="organization-title") + txt("country", ac="country-name") + txt("website", "url", req=False, ac="url", ph="https://")
    s2 = sel("org_type") + sel("aum") + radios("regulated") + txt("regulator", req=False, ph=f["ph_regulator"]) + sel("decision_role") + sel("budget") + sel("timeline")
    s3 = chips("services") + chips("assets") + txt("markets", req=False, ph=f["ph_markets"]) + sel("strategy_style", False) + sel("horizon", False) + \
         f'<div class="fld full"><label for="f-message">{f["message"]} <small>({f["optional"]})</small></label><textarea id="f-message" name="message" rows="4" maxlength="3000" placeholder="{e(f["ph_message"])}"></textarea></div>'
    s4 = sel("history_years", False) + sel("trades", False) + sel("data_format", False) + chips("delivery") + chips("infrastructure") + chips("security") + \
         f'<label class="check full"><input type="checkbox" name="professional" required><span>{f["professional"]}</span></label>' + \
         f'<label class="check full"><input type="checkbox" name="consent" required><span>{f["consent"]}</span></label>'
    steps = "".join(f'<fieldset class="step" data-step="{n}"{"" if n == 0 else " hidden"}><legend class="visually-hidden">{st[n]}</legend><div class="grid">{b}</div></fieldset>' for n, b in enumerate([s1, s2, s3, s4]))
    msgs = json.dumps({k: f[k] for k in ("next", "back", "submit", "sending", "required", "step_of")}, ensure_ascii=False)
    return f"""<form id="lead" class="lead-form" novalidate data-endpoint="{ENDPOINT}" data-lang="{lang}">
<ol class="lf-prog">{prog}</ol>
<p class="lf-count" aria-live="polite"></p>
<div class="hpf" aria-hidden="true"><label>{f["hp"]}<input name="hp" tabindex="-1" autocomplete="off"></label></div>
{steps}
<p class="lf-err" role="alert" hidden></p>
<div class="lf-nav"><button type="button" class="btn btn-outline-dark lf-back" hidden>{f["back"]}</button><button type="button" class="btn btn-accent lf-next">{f["next"]}</button><button type="submit" class="btn btn-accent lf-send" hidden>{f["submit"]}</button></div>
</form>
<div class="lead-ok" hidden><svg viewBox="0 0 48 48" class="ico" aria-hidden="true"><circle cx="24" cy="24" r="20"/><path d="M15 25l6 6 12-14" class="ac"/></svg><h3>{f["ok_h"]}</h3><p>{f["ok_p"]} <b class="lf-ref" dir="ltr"></b></p></div>
<p class="lf-fail" hidden>{f["err"]} <a href="mailto:info@signalswarm.net" dir="ltr">info@signalswarm.net</a>.</p>
<script>window.LF_T={msgs}</script>"""

# -------------------------------------------------------------- template ---
def page(t):
    up = "../" if t["path"] else ""
    url = f'{SITE}/{t["path"]}'
    img = f'{SITE}/assets/og-{t["lang"]}.png'
    e = escape
    nav = "".join(f'<li class="nav-item"><a class="nav-link" href="#{a}">{l}</a></li>' for a, l in t["nav"])
    stats = "".join(f'<div class="stat"><b><bdi dir="ltr">{n}</bdi></b><span>{l}</span></div>' for n, l in t["stats"])
    offers = ""
    for i, (k, h, p, items, best) in enumerate(t["offers"], 1):
        lis = "".join(f"<li>{x}</li>" for x in items)
        offers += f'''<div class="col-md-6"><article class="offer">
<div class="offer-top">{icon(k)}<span class="offer-n" dir="ltr">0{i}</span></div>
<h3>{h}</h3><p class="offer-p">{p}</p><ul class="ticks">{lis}</ul>
<p class="offer-for"><span>{t["for_label"]}</span> {best}</p></article></div>'''
    flow = "".join(f'<li class="flow-step">{icon(k,"ico ico-sm")}<h4>{h}</h4><p>{p}</p></li>' for k, h, p in t["flow"])
    proc = "".join(f'<li class="proc-step"><span class="proc-n" dir="ltr">{i}</span><h4>{h}</h4><p>{p}</p></li>' for i, (h, p) in enumerate(t["process"], 1))
    lic = ""
    for i, (h, p, items) in enumerate(t["lic"]):
        feat = " feat" if i == t["lic_feat"] else ""
        lis = "".join(f"<li>{x}</li>" for x in items)
        lic += f'<div class="col-sm-6 col-lg-3"><div class="lic{feat}"><h4>{h}</h4><p>{p}</p><ul class="ticks">{lis}</ul></div></div>'
    tiles = "".join(f'<div class="col-6"><div class="tile"><div class="h4 fw-bold mb-1">{h}</div><small>{p}</small></div></div>' for h, p in t["tiles"])
    trust = "".join(f'<div class="col-sm-6 col-lg-3"><div class="trust"><h5>{h}</h5><p>{p}</p></div></div>' for h, p in t["trust"])
    alpha = "".join(f'<div class="col-sm-6"><div class="card-s"><div class="num" dir="ltr">{c}</div><h5 class="fw-semibold">{h}</h5><p class="text-secondary mb-0">{p}</p></div></div>' for c, (h, p) in zip("ABCD", t["alpha"]))
    clients = "".join(f'<div class="col-sm-6 col-lg"><div class="client"><h5>{h}</h5><p>{p}</p></div></div>' for h, p in t["clients"])
    faq = "".join(f'''<div class="accordion-item"><h3 class="accordion-header"><button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#q{i}" aria-expanded="false" aria-controls="q{i}">{q}</button></h3>
<div id="q{i}" class="accordion-collapse collapse" data-bs-parent="#faqacc"><div class="accordion-body">{a}</div></div></div>''' for i, (q, a) in enumerate(t["faq"]))
    topics = "".join(f'<a class="topic" href="mailto:info@signalswarm.net?subject={e(x)}">{x}</a>' for x in t["ct_topics"])
    return f'''<!doctype html>
<html lang="{t["lang"]}" dir="{t["dir"]}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{SITE}/"><link rel="alternate" hreflang="ar" href="{SITE}/ar/"><link rel="alternate" hreflang="x-default" href="{SITE}/">
<link rel="icon" href="{up}assets/logo.svg" type="image/svg+xml"><meta name="theme-color" content="#070d1a">
<meta property="og:type" content="website"><meta property="og:site_name" content="SignalSwarm">
<meta property="og:url" content="{url}"><meta property="og:locale" content="{t["locale"]}"><meta property="og:locale:alternate" content="{t["alt_locale"]}">
<meta property="og:title" content="{e(t["og_title"])}">
<meta property="og:description" content="{e(t["og_desc"])}">
<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(t["og_alt"])}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(t["og_title"])}"><meta name="twitter:description" content="{e(t["og_desc"])}"><meta name="twitter:image" content="{img}">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/{t["bootstrap"]}" rel="stylesheet">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{t["font"]}&display=swap" rel="stylesheet">
<link href="{up}assets/style.css" rel="stylesheet">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Organization","name":"SignalSwarm Information Technology L.L.C.","url":"{SITE}/","logo":"{SITE}/assets/logo.svg","email":"info@signalswarm.net","sameAs":["https://www.linkedin.com/company/110666025/"],"address":{{"@type":"PostalAddress","streetAddress":"Al Gurg Tower 3, Office 383-0, 22 6C St, Riggat Al Buteen, Deira","addressLocality":"Dubai","addressCountry":"AE"}}}}</script>
</head>
<body>
<a class="visually-hidden-focusable skip" href="#offer">{t["nav"][0][1]}</a>
<nav class="navbar navbar-expand-lg navbar-dark fixed-top">
 <div class="container">
  <a class="navbar-brand brand-mark" href="./" dir="ltr"><img src="{up}assets/logo.svg" alt="" width="30" height="30" class="me-2">SIGNAL<span>SWARM</span></a>
  <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#nav" aria-controls="nav" aria-expanded="false" aria-label="Menu"><span class="navbar-toggler-icon"></span></button>
  <div class="collapse navbar-collapse" id="nav">
   <ul class="navbar-nav ms-auto">{nav}<li class="nav-item"><a class="nav-link lang-switch" href="{t["other"]}" lang="{t["other_lang"]}" hreflang="{t["other_lang"]}">{t["other_label"]}</a></li></ul>
  </div>
 </div>
</nav>

<header class="hero"><div class="hero-art" aria-hidden="true"></div>
 <div class="container">
  <div class="row g-5 align-items-center">
   <div class="col-lg-7">
    <p class="eyebrow">{t["eyebrow"]}</p>
    <h1 class="fw-bold mb-4">{t["h1"]}</h1>
    <p class="lead mb-5">{t["lead"]}</p>
    <div class="d-flex flex-wrap gap-3"><a href="#contact" class="btn btn-accent btn-lg px-4">{t["cta1"]}</a><a href="#offer" class="btn btn-outline-dark btn-lg px-4">{t["cta2"]}</a></div>
   </div>
   <div class="col-lg-5"><figure class="hero-fig">{HERO_CHART}<figcaption>{t["chart_caption"]}</figcaption></figure></div>
  </div>
  <div class="stats">{stats}</div>
 </div>
</header>

<section id="offer">
 <div class="container">
  <div class="sec-head"><p class="eyebrow">{t["offer_eye"]}</p><h2 class="fw-bold">{t["offer_h"]}</h2><p class="text-secondary">{t["offer_sub"]}</p></div>
  <div class="row g-4">{offers}</div>
 </div>
</section>

<section id="engine" class="dark">
 <div class="container">
  <div class="sec-head"><p class="eyebrow">{t["flow_eye"]}</p><h2 class="fw-bold">{t["flow_h"]}</h2></div>
  <ol class="flow">{flow}</ol>
 </div>
</section>

<section id="process" class="bg-soft">
 <div class="container">
  <div class="sec-head"><p class="eyebrow">{t["proc_eye"]}</p><h2 class="fw-bold">{t["proc_h"]}</h2><p class="text-secondary">{t["proc_sub"]}</p></div>
  <ol class="proc">{proc}</ol>
 </div>
</section>

<section id="licensing">
 <div class="container">
  <div class="sec-head"><p class="eyebrow">{t["lic_eye"]}</p><h2 class="fw-bold">{t["lic_h"]}</h2><p class="text-secondary">{t["lic_sub"]}</p></div>
  <div class="row g-4">{lic}</div>
 </div>
</section>

<section id="technology" class="dark">
 <div class="container">
  <div class="row g-5 align-items-center">
   <div class="col-lg-6"><p class="eyebrow">{t["tech_eye"]}</p><h2 class="fw-bold mb-4">{t["tech_h"]}</h2><p class="text-muted-l">{t["tech_p"]}</p></div>
   <div class="col-lg-6"><div class="row g-3 text-center">{tiles}</div></div>
  </div>
  <h3 class="trust-h">{t["trust_h"]}</h3>
  <div class="row g-4">{trust}</div>
 </div>
</section>

<section id="alpha" class="bg-soft">
 <div class="container">
  <div class="row g-5">
   <div class="col-lg-5"><p class="eyebrow">{t["alpha_eye"]}</p><h2 class="fw-bold mb-4">{t["alpha_h"]}</h2><p class="text-secondary">{t["alpha_p"]}</p></div>
   <div class="col-lg-7"><div class="row g-3">{alpha}</div></div>
  </div>
  <div class="metrics mt-5" dir="ltr">
   <span>Sharpe / Sortino</span><span>Information ratio</span><span>IC &amp; IC decay</span><span>Hit rate</span><span>Payoff ratio</span><span>Max drawdown</span><span>Factor attribution</span><span>Turnover</span><span>Slippage &amp; TCA</span><span>Walk-forward validation</span>
  </div>
 </div>
</section>

<section id="clients" class="dark">
 <div class="container">
  <div class="sec-head"><p class="eyebrow">{t["cl_eye"]}</p><h2 class="fw-bold">{t["cl_h"]}</h2></div>
  <div class="row g-3">{clients}</div>
 </div>
</section>

<section id="faq">
 <div class="container">
  <div class="row g-5">
   <div class="col-lg-4"><p class="eyebrow">{t["faq_eye"]}</p><h2 class="fw-bold">{t["faq_h"]}</h2></div>
   <div class="col-lg-8"><div class="accordion" id="faqacc">{faq}</div></div>
  </div>
 </div>
</section>

<section id="contact" class="bg-soft">
 <div class="container">
  <div class="row g-5">
   <div class="col-lg-4">
    <p class="eyebrow">{t["ct_eye"]}</p>
    <h2 class="fw-bold mb-3">{t["ct_h"]}</h2>
    <p class="text-secondary">{t["ct_p"]}</p>
    <div class="company mt-4">
     <img src="{up}assets/logo.svg" alt="" width="40" height="40" class="mb-3">
     <h6 class="fw-semibold">{t["company"]}</h6>
     <p class="text-secondary mb-1">{t["address"]}</p>
     <p class="text-secondary small">{t["licence"]}</p>
     <a href="mailto:info@signalswarm.net" class="d-block mb-1" dir="ltr">info@signalswarm.net</a>
     <a href="https://www.linkedin.com/company/110666025/" target="_blank" rel="noopener">LinkedIn</a>
    </div>
   </div>
   <div class="col-lg-8">{lead_form(t["lang"])}</div>
  </div>
 </div>
</section>

<footer>
 <div class="container">
  <p class="disc">{t["disclaimer"]}</p>
  <div class="d-flex flex-column flex-md-row justify-content-between gap-2">
   <span>&copy; <span id="y">2026</span> {t["company"]}</span>
   <span><a href="#top" onclick="scrollTo(0,0);return false">{t["back_top"]}</a> &middot; <a href="{t["other"]}" lang="{t["other_lang"]}">{t["other_label"]}</a></span>
  </div>
 </div>
</footer>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="{up}assets/lead.js" defer></script>
<script>document.getElementById('y').textContent=new Date().getFullYear();document.querySelectorAll('#nav .nav-link').forEach(a=>a.addEventListener('click',()=>{{const c=document.getElementById('nav');if(c.classList.contains('show'))bootstrap.Collapse.getOrCreateInstance(c).hide()}}))</script>
</body>
</html>
'''

if __name__ == "__main__":
    for t in (EN, AR):
        out = ROOT / t["path"] / "index.html"
        out.write_text(page(t), encoding="utf-8")
        print("wrote", out.relative_to(ROOT))
