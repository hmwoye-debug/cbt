/* 만점각 시험 가이드 → 본체 CBT 이동 클릭 계측 (GA4 guide_to_cbt)
   - 가이드 글에서 본체(/, /?subject=...)로 가는 링크를 누를 때 1회 전송
   - 같은 탭 이동은 gtag 배치 전송(~5초) 전에 페이지가 바뀌어 이벤트가 사라지므로,
     클릭 기록만 남기고 본체(index.html) 첫 화면에서 1회 전송합니다.
     새 탭/새 창(target=_blank)이나 보조키 클릭은 가이드 페이지가 남아 있으므로 여기서 바로 전송합니다.
   - 개인정보 없음 · gtag가 없거나 차단돼도 조용히 무시 */
(function(){
  "use strict";
  function trackEvent(name, params){
    try{
      if (typeof window.gtag === "function") window.gtag("event", name, params || {});
    }catch(e){}
  }
  function guideSlug(){
    var m = /\/([^\/]+)\.html$/.exec(location.pathname || "");
    return m ? m[1] : "guide";
  }
  document.addEventListener("click", function(e){
    var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
    if (!a) return;
    var raw = a.getAttribute("href") || "";
    if (!raw || raw.charAt(0) === "#" || /^(mailto|tel|javascript):/i.test(raw)) return;
    var u;
    try{ u = new URL(a.href, location.href); }catch(err){ return; }
    /* 본체 도메인(manjeomgak.com)의 홈·종목 목록만 CBT 이동으로 봅니다 (로컬 검증용 같은 호스트 포함) */
    if (u.hostname !== location.hostname && !/(^|\.)manjeomgak\.com$/i.test(u.hostname)) return;
    var path = u.pathname || "/";
    if (path !== "/" && path !== "/index.html") return;
    var slug = guideSlug();
    var target = (path + u.search).slice(0, 100);
    var newTab = !!(a.target && a.target !== "_self") || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey
                 || (typeof e.button === "number" && e.button !== 0);
    if (!newTab){
      var stored = false;
      try{
        localStorage.setItem("mg:guide_cbt", JSON.stringify({ slug: slug, href: target, ts: Date.now() }));
        stored = true;
      }catch(err){}
      if (stored) return;
    }
    trackEvent("guide_to_cbt", { guide_slug: slug, target_href: target });
  }, true);
})();
