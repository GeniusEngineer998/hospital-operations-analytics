# LinkedIn post — ready to publish

Attach 3–4 chart images from `reports/figures/` (01, 02, 03 and 05 work best).
The synthetic-data line is part of the post and should stay.

---

## English version

🏥 I built a complete hospital operations data analysis project — from data
generation to SQL, Excel, Power BI and an interactive dashboard.

The project analyses one full year of surgeries at a fictional hospital:
18,280 scheduled operations across 8 departments, 10 operating rooms,
32 surgeons, 14 anesthesiologists and 10 nursing teams.

📊 Key findings:
• 16,371 surgeries completed (89.6%) and 1,909 cancelled (10.4%)
• Top cancellation reason: patient illness/infection (25.9%), followed by
  no ICU/ward bed (17.5%) and emergency cases taking priority (11.4%)
• Elective surgery cancels at 14.1% vs just 1.0% for emergencies — elective
  patients carry almost all of the disruption
• Monday is the worst day (13.8% cancelled) because weekend emergencies
  compete with the Monday elective list
• 37% of cancellations happen on the day of surgery or in the operating
  room — the most wasteful kind
• Ophthalmology cancels most (14.2%); Neurosurgery least (7.7%)
• Operating rooms run at ~84% utilization, yet cancellations stay high:
  a sign of an over-committed elective schedule

🛠️ What I built:
• Python + Pandas data pipeline with realistic seasonality, weekday effects
  and staff-level variation
• SQL schema and 12 analytical queries on a SQLite database
• Excel workbook with live-formula KPIs and full staff performance sheets
• Power BI star-schema model with DAX measures
• Interactive dashboard with department/month/status filters
• Detailed English report (Markdown + PDF) with prioritized recommendations:
  pre-assessment screening, protected elective capacity, Monday list redesign

The data is synthetic (fictional hospital and staff), generated with a fixed
seed so every number is fully reproducible across Python, SQL, Excel,
Power BI and the dashboard.

#DataAnalysis #Python #Pandas #SQL #Excel #PowerBI #HealthcareAnalytics #DataVisualization

---

## النسخة العربية

🏥 خلصت مشروع تحليل بيانات كامل لعمليات مستشفى — من بناء البيانات لحد SQL وExcel وPower BI ولوحة تحليل تفاعلية.

المشروع بيحلل سنة كاملة من العمليات في مستشفى افتراضية: 18,280 عملية مجدولة في 8 أقسام و10 غرف عمليات، مع 32 جراحًا و14 طبيب تخدير و10 فرق تمريض.

📊 أهم النتائج:
• اكتملت 16,371 عملية (89.6%) واتلغت 1,909 عملية (10.4%)
• أكبر سبب للإلغاء: مرض أو عدوى عند المريض (25.9%)، وبعده عدم توفر سرير رعاية أو قسم (17.5%) وأولوية الحالات الطارئة (11.4%)
• العمليات الاختيارية بتتلغي بنسبة 14.1% مقابل 1.0% بس للطوارئ
• يوم الاتنين هو الأسوأ (13.8% إلغاء) بسبب ضغط طوارئ الويك إند على قائمة العمليات
• 37% من الإلغاءات بتحصل في نفس يوم العملية أو جوه غرفة العمليات، وده الأكثر هدرًا
• أعلى قسم في الإلغاء: الرمد (14.2%)، وأقل قسم: جراحة المخ والأعصاب (7.7%)
• نسبة تشغيل غرف العمليات حوالي 84%، ومع ذلك الإلغاء عالي، وده مؤشر على جدولة اختيارية مضغوطة زيادة عن اللزوم

🛠️ اللي بنيته:
• خط بيانات بـPython وPandas بموسمية وتأثير أيام الأسبوع واختلافات بين أفراد الطاقم
• قاعدة بيانات SQL بـ12 استعلام تحليلي
• ملف Excel بمؤشرات ومعادلات حية وتقارير أداء كاملة للطاقم
• نموذج Power BI بنظام Star Schema ومقاييس DAX
• لوحة تحليل تفاعلية بفلاتر القسم والشهر وحالة العملية
• تقرير مفصل بالإنجليزية (Markdown وPDF) بتوصيات مرتبة بالأولوية

البيانات تجريبية لمستشفى وطاقم افتراضيين، وكل الأرقام قابلة لإعادة الإنتاج بنفس النتائج في كل الأدوات.

#DataAnalysis #Python #Pandas #SQL #Excel #PowerBI #HealthcareAnalytics #تحليل_بيانات
