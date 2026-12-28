/* The next thousandth day of the struggle: 8,000 until that day is over, then 9,000, and so on. Fills every element with
   a data-next attribute. Day 1 is 18 May 2007, so 17 May is day 0, and the day turns at midnight in Korea: the same
   count as at the top of the calendar page (index.html); change both together. */
(function(){
  var DAY = 864e5, ZERO = Date.UTC(2007, 4, 17);
  function date(d, lang, o){ o.timeZone = "UTC"; return d.toLocaleDateString(lang, o); }
  function fill(){
    var today = Math.floor((Date.now() + 9 * 36e5 - ZERO) / DAY), n = Math.ceil(today / 1000) * 1000, left = n - today;
    var d = new Date(ZERO + n * DAY), long = { year: "numeric", month: "long", day: "numeric" };
    var text = {
      n: n.toLocaleString("en-US"),
      "date-ko": date(d, "ko-KR", long), "date-en": date(d, "en-US", long),
      "weekday-ko": date(d, "ko-KR", { weekday: "long" }), "weekday-en": date(d, "en-US", { weekday: "long" }),
      "left-ko": left ? left + "일 남음" : "오늘",
      "left-en": left ? left + (left === 1 ? " day to go" : " days to go") : "Today"
    };
    document.querySelectorAll("[data-next]").forEach(function(e){ e.textContent = text[e.getAttribute("data-next")]; });
  }
  fill(); setInterval(fill, 60000);
})();
