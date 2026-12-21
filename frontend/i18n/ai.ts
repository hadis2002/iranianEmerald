export const en = {
  title:'Local language assistant', draft:'AI output is a draft. It never approves an agreement or replaces review by both parties.',
  consent:'I consent to processing the selected text and audio on the store’s own servers.', recording:'I consent to recording and transcribing voice notes in this room.',
  policy:'Consent is optional and can be withdrawn. Both parties must consent before processing starts. Originals and edits are retained with the private trade record; contact support for retention or deletion requests.',
  save:'Save consent', needed:'Waiting for consent from both parties', source:'Text to process', task:'Task', summary:'Summary', translation:'Translation', extraction:'Extract trade terms', draftTask:'Agreement draft', transcript:'Original transcript',
  language:'Output language', original:'Original language', run:'Process locally', queued:'Queued', running:'Processing', succeeded:'Ready for review', failed:'Needs attention',
  unavailable:'Processing could not finish. Check the source or try again later. Text negotiation and formal proposals remain available.', review:'Review the result carefully; language detection or transcription may be uncertain.',
  edit:'Create an edited version', cancel:'Cancel', version:'Version', author:'By', human:'Human edit', model:'Local model', history:'Earlier versions', more:'Load earlier results',
  record:'Record a voice note', stop:'Stop recording', send:'Send for transcription', listen:'Listen to voice note', recordingNow:'Recording your microphone', chunk:'Voice notes use chunks of up to three minutes. Calls and negotiations have no session-duration quota.',
  microphone:'Microphone access is unavailable. Check your browser permissions.', audioTooLarge:'This audio chunk exceeds the upload limit. Record a shorter chunk.', present:'Online recently', absent:'Not currently connected'
} as const
export const fa: Record<keyof typeof en,string> = {
  title:'دستیار زبان محلی', draft:'خروجی AI پیش‌نویس است. هیچ توافقی را تأیید نمی‌کند و جای بررسی دو طرف را نمی‌گیرد.',
  consent:'با پردازش متن و صوت انتخاب‌شده روی سرورهای خود فروشگاه موافقم.', recording:'با ضبط و رونویسی پیام صوتی در این اتاق موافقم.',
  policy:'رضایت اختیاری و قابل لغو است. پردازش به رضایت هر دو طرف نیاز دارد. نسخه اصلی و اصلاحات همراه پرونده خصوصی نگهداری می‌شوند؛ برای مدت نگهداری یا حذف با پشتیبانی تماس بگیرید.',
  save:'ذخیره رضایت', needed:'در انتظار رضایت هر دو طرف', source:'متن برای پردازش', task:'نوع پردازش', summary:'خلاصه', translation:'ترجمه', extraction:'استخراج شروط تجاری', draftTask:'پیش‌نویس توافق', transcript:'رونویسی اصلی',
  language:'زبان خروجی', original:'زبان اصلی', run:'پردازش محلی', queued:'در صف', running:'در حال پردازش', succeeded:'آماده بررسی', failed:'نیازمند توجه',
  unavailable:'پردازش کامل نشد. متن را بررسی یا بعداً دوباره تلاش کنید. مذاکره متنی و پیشنهاد رسمی در دسترس است.', review:'خروجی را با دقت بررسی کنید؛ تشخیص زبان یا رونویسی ممکن است نامطمئن باشد.',
  edit:'ساخت نسخه اصلاح‌شده', cancel:'لغو', version:'نسخه', author:'توسط', human:'اصلاح انسانی', model:'مدل محلی', history:'نسخه‌های پیشین', more:'نمایش خروجی‌های پیشین',
  record:'ضبط پیام صوتی', stop:'پایان ضبط', send:'ارسال برای رونویسی', listen:'شنیدن پیام صوتی', recordingNow:'در حال ضبط میکروفون شما', chunk:'پیام صوتی در قطعه‌های حداکثر سه‌دقیقه‌ای پردازش می‌شود. تماس و مذاکره سهمیه زمانی جلسه ندارند.',
  microphone:'دسترسی به میکروفون ممکن نیست. مجوز مرورگر را بررسی کنید.', audioTooLarge:'حجم این قطعه صوتی بیش از حد بارگذاری است. قطعه کوتاه‌تری ضبط کنید.', present:'اخیراً آنلاین', absent:'در حال حاضر متصل نیست'
}
export const ar: Record<keyof typeof en,string> = {
  title:'مساعد اللغة المحلي', draft:'نتيجة الذكاء الاصطناعي مسودة. لا توافق على أي اتفاق ولا تحل محل مراجعة الطرفين.',
  consent:'أوافق على معالجة النص والصوت المحددين على خوادم المتجر الخاصة.', recording:'أوافق على تسجيل وتفريغ الرسائل الصوتية في هذه الغرفة.',
  policy:'الموافقة اختيارية ويمكن سحبها. تتطلب المعالجة موافقة الطرفين. تُحفظ النسخ الأصلية والتعديلات مع السجل الخاص؛ تواصل مع الدعم لطلبات الاحتفاظ أو الحذف.',
  save:'حفظ الموافقة', needed:'بانتظار موافقة الطرفين', source:'النص للمعالجة', task:'المهمة', summary:'ملخص', translation:'ترجمة', extraction:'استخراج الشروط التجارية', draftTask:'مسودة اتفاق', transcript:'التفريغ الأصلي',
  language:'لغة النتيجة', original:'اللغة الأصلية', run:'معالجة محلية', queued:'في الانتظار', running:'قيد المعالجة', succeeded:'جاهز للمراجعة', failed:'بحاجة للانتباه',
  unavailable:'تعذر إكمال المعالجة. راجع النص أو حاول لاحقاً. المحادثة النصية والعروض الرسمية متاحة.', review:'راجع النتيجة بعناية؛ قد يكون اكتشاف اللغة أو التفريغ غير مؤكد.',
  edit:'إنشاء نسخة معدلة', cancel:'إلغاء', version:'النسخة', author:'بواسطة', human:'تعديل بشري', model:'نموذج محلي', history:'النسخ السابقة', more:'تحميل النتائج السابقة',
  record:'تسجيل رسالة صوتية', stop:'إيقاف التسجيل', send:'إرسال للتفريغ', listen:'استماع للرسالة', recordingNow:'يجري تسجيل الميكروفون', chunk:'تُعالج الرسائل الصوتية بمقاطع لا تتجاوز ثلاث دقائق. لا توجد حصة زمنية لجلسات الاتصال والتفاوض.',
  microphone:'الميكروفون غير متاح. تحقق من أذونات المتصفح.', audioTooLarge:'يتجاوز هذا المقطع حد الرفع. سجل مقطعاً أقصر.', present:'متصل مؤخراً', absent:'غير متصل حالياً'
}
export const tr: Record<keyof typeof en,string> = {
  title:'Yerel dil yardımcısı', draft:'Yapay zekâ çıktısı taslaktır. Anlaşmayı onaylamaz ve iki tarafın incelemesinin yerini tutmaz.',
  consent:'Seçilen metin ve sesin mağazanın kendi sunucularında işlenmesine izin veriyorum.', recording:'Bu odada sesli notların kaydedilmesine ve yazıya çevrilmesine izin veriyorum.',
  policy:'Onay isteğe bağlıdır ve geri çekilebilir. İşlem için iki tarafın onayı gerekir. Özgün kayıtlar ve düzenlemeler özel ticaret kaydıyla saklanır; saklama veya silme talepleri için desteğe başvurun.',
  save:'Onayı kaydet', needed:'İki tarafın onayı bekleniyor', source:'İşlenecek metin', task:'İşlem', summary:'Özet', translation:'Çeviri', extraction:'Ticari koşulları çıkar', draftTask:'Anlaşma taslağı', transcript:'Özgün döküm',
  language:'Çıktı dili', original:'Özgün dil', run:'Yerel olarak işle', queued:'Sırada', running:'İşleniyor', succeeded:'İncelemeye hazır', failed:'İnceleme gerekiyor',
  unavailable:'İşlem tamamlanamadı. Kaynağı kontrol edin veya daha sonra deneyin. Metin görüşmesi ve resmî teklifler kullanılabilir.', review:'Sonucu dikkatle inceleyin; dil algılama veya döküm belirsiz olabilir.',
  edit:'Düzenlenmiş sürüm oluştur', cancel:'İptal', version:'Sürüm', author:'Düzenleyen', human:'İnsan düzenlemesi', model:'Yerel model', history:'Önceki sürümler', more:'Önceki sonuçları yükle',
  record:'Sesli not kaydet', stop:'Kaydı durdur', send:'Döküm için gönder', listen:'Sesli notu dinle', recordingNow:'Mikrofonunuz kaydediliyor', chunk:'Sesli notlar en fazla üç dakikalık parçalar halinde işlenir. Arama ve müzakere oturumlarında süre kotası yoktur.',
  microphone:'Mikrofona erişilemiyor. Tarayıcı izinlerini kontrol edin.', audioTooLarge:'Bu ses parçası yükleme sınırını aşıyor. Daha kısa bir parça kaydedin.', present:'Yakın zamanda çevrimiçi', absent:'Şu anda bağlı değil'
}
