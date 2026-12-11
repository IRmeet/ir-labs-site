/* IR Labs(아이알랩스) 공통 스크립트 */
  /* 문의 양식 설정
     accessKey에 Web3Forms(https://web3forms.com) 무료 키를 넣으면 양식 내용이 inbox 메일로 바로 도착합니다.
     키가 비어 있으면 방문자의 메일 앱에 inbox 주소로 쓴 문의 메일 초안을 엽니다. */
  var INQUIRY = {
    inbox: 'Dongsu.shin@irlabs.co.kr',
    endpoint: 'https://api.web3forms.com/submit',
    accessKey: '3d1deedb-0200-4fe7-8da7-85c7343febb5'
  };

  (function () {
    /* 예전 한 페이지 주소(#services 등)로 들어오면 새 페이지로 보냅니다 */
    var moved = { services: '/services/', programs: '/programs/', difference: '/difference/', insights: '/insights/',
                  research: '/insights/', about: '/about/', contact: '/contact/' };
    var h = location.hash.replace('#', '');
    if ((location.pathname === '/' || location.pathname === '/index.html') && moved[h]) { location.replace(moved[h]); return; }

    var form = document.getElementById('contact-form');
    var note = document.getElementById('form-note');
    var submit = document.getElementById('f-submit');

    function collect() {
      var data = {};
      var interests = [];
      Array.prototype.forEach.call(form.elements, function (el) {
        if (!el.name || el.name === 'botcheck') return;
        if (el.type === 'checkbox') { if (el.checked && el.name === '관심 분야') interests.push(el.value); return; }
        data[el.name] = el.value.trim();
      });
      data['관심 분야'] = interests.join(', ') || '선택 안 함';
      return data;
    }

    function asText(data) {
      return Object.keys(data).map(function (k) { return k + ': ' + data[k]; }).join('\n');
    }

    if (form) form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.botcheck && form.botcheck.checked) return;
      var missing = Array.prototype.filter.call(form.querySelectorAll('[required]'), function (el) { return !el.value.trim(); });
      if (missing.length) { note.textContent = '회사명, 성함, 회신받을 이메일, 문의 내용을 채워 주세요.'; missing[0].focus(); return; }
      if (!document.getElementById('f-consent').checked) { note.textContent = '개인정보 수집·이용에 동의해 주세요.'; return; }

      var data = collect();
      var subject = '[IR Labs 자문 문의] ' + data['회사명'];

      if (!INQUIRY.accessKey) {
        note.textContent = '메일 앱에서 문의 메일 초안을 엽니다. 열리지 않으면 ' + INQUIRY.inbox + ' 로 보내 주세요.';
        window.location.href = 'mailto:' + INQUIRY.inbox + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(asText(data));
        return;
      }

      submit.disabled = true;
      note.textContent = '보내는 중입니다.';
      var payload = Object.assign({ access_key: INQUIRY.accessKey, subject: subject, from_name: 'IR Labs 홈페이지', replyto: data['회신 연락처'] }, data);
      fetch(INQUIRY.endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify(payload)
      }).then(function (r) { return r.json(); }).then(function (res) {
        if (res && res.success) {
          form.reset();
          note.textContent = '문의가 접수되었습니다. 영업일 기준 5일 이내에 회신드리겠습니다.';
        } else {
          throw new Error('fail');
        }
      }).catch(function () {
        note.textContent = '전송하지 못했습니다. 잠시 후 다시 시도하시거나 ' + INQUIRY.inbox + ' 로 메일을 보내 주세요.';
      }).finally(function () { submit.disabled = false; });
    });

    var copyBtn = document.getElementById('copy-mail');
    if (copyBtn) copyBtn.addEventListener('click', function () {
      var btn = this;
      var text = document.getElementById('inq-mail').textContent;
      function selectIt() {
        var r = document.createRange(); r.selectNodeContents(document.getElementById('inq-mail'));
        var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { btn.textContent = '복사됨'; }, selectIt);
      } else { selectIt(); }
    });

    var sub = document.getElementById('subscribe-form');
    if (sub) sub.addEventListener('submit', function (e) { e.preventDefault(); });

    /* 첫 화면 영상: 소리 없이 반복 재생하고, 버튼을 누르면 소리와 함께 처음부터 재생합니다 */
    (function () {
      var v = document.getElementById('film-video');
      var b = document.getElementById('film-sound');
      if (!v || !b) return;
      var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (reduce) { v.removeAttribute('autoplay'); v.pause(); }
      else { var r0 = v.play(); if (r0 && r0.catch) r0.catch(function () {}); }
      b.addEventListener('click', function () {
        v.loop = false; v.muted = false; v.controls = true; v.currentTime = 0;
        var r = v.play(); if (r && r.catch) r.catch(function () {});
        b.hidden = true;
      });
      v.addEventListener('ended', function () { b.hidden = false; });
    })();

  })();
