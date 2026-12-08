(function () {
  'use strict';

  var prefersReducedMotion = window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ------------------------------------------------------------------------
     1. Mobile Navigation Drawer
     ------------------------------------------------------------------------ */
  var menuToggle = document.getElementById('menu-toggle');
  var mobileMenu = document.getElementById('mobile-menu');

  function setMenuOpen(isOpen) {
    if (!menuToggle || !mobileMenu) return;
    menuToggle.setAttribute('aria-expanded', String(isOpen));
    menuToggle.setAttribute('aria-label', isOpen ? '關閉導覽選單' : '開啟導覽選單');
    mobileMenu.classList.toggle('is-open', isOpen);
    mobileMenu.setAttribute('aria-hidden', String(!isOpen));
    document.body.style.overflow = isOpen ? 'hidden' : '';
  }

  if (menuToggle && mobileMenu) {
    menuToggle.addEventListener('click', function () {
      var expanded = menuToggle.getAttribute('aria-expanded') === 'true';
      setMenuOpen(!expanded);
    });

    mobileMenu.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        setMenuOpen(false);
      });
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && menuToggle.getAttribute('aria-expanded') === 'true') {
        setMenuOpen(false);
        menuToggle.focus();
      }
    });
  }

  /* ------------------------------------------------------------------------
     2. Scroll Reveals via IntersectionObserver (B7: Single trigger)
     ------------------------------------------------------------------------ */
  var revealItems = document.querySelectorAll('[data-reveal]');

  if (revealItems.length > 0) {
    if (prefersReducedMotion || !('IntersectionObserver' in window)) {
      revealItems.forEach(function (el) {
        el.classList.add('is-visible');
      });
    } else {
      var revealVisibleNow = function () {
        var vh = window.innerHeight || document.documentElement.clientHeight;
        revealItems.forEach(function (el) {
          if (el.classList.contains('is-visible')) return;
          var rect = el.getBoundingClientRect();
          if (rect.top < vh + 40 && rect.bottom > 0) {
            el.classList.add('is-visible');
          }
        });
      };

      var revealObserver = new IntersectionObserver(
        function (entries, observer) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-visible');
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.01, rootMargin: '0px 0px 40px 0px' }
      );

      revealItems.forEach(function (el) {
        revealObserver.observe(el);
      });
      window.addEventListener('scroll', revealVisibleNow, { passive: true });
      revealVisibleNow();
    }
  }

  /* ------------------------------------------------------------------------
     3. Mandatory Tagline Reveal (B11: Word-by-word rAF-throttled reveal)
     ------------------------------------------------------------------------ */
  var manifestoSection = document.getElementById('manifesto');
  var revealWords = document.querySelectorAll('.reveal-word');

  if (manifestoSection && revealWords.length > 0) {
    if (prefersReducedMotion) {
      revealWords.forEach(function (word) {
        word.classList.add('is-active');
      });
    } else {
      var ticking = false;

      var updateWordReveal = function () {
        ticking = false;
        var rect = manifestoSection.getBoundingClientRect();
        var viewportHeight = window.innerHeight || document.documentElement.clientHeight;
        var startTrigger = viewportHeight * 0.85;
        var totalTravel = rect.height + viewportHeight * 0.25;
        var traveled = startTrigger - rect.top;
        var progress = Math.max(0, Math.min(1, traveled / totalTravel));
        var activeCount = Math.floor(progress * (revealWords.length + 1));

        revealWords.forEach(function (word, idx) {
          if (idx < activeCount) {
            word.classList.add('is-active');
          } else {
            word.classList.remove('is-active');
          }
        });
      };

      var requestTick = function () {
        if (!ticking) {
          window.requestAnimationFrame(updateWordReveal);
          ticking = true;
        }
      };

      window.addEventListener('scroll', requestTick, { passive: true });
      window.addEventListener('resize', requestTick, { passive: true });
      updateWordReveal();
    }
  }

  /* ------------------------------------------------------------------------
     4. Home Portfolio Quick Filtering & Empty State
     ------------------------------------------------------------------------ */
  var filterButtons = document.querySelectorAll('[data-filter]');
  var searchInput = document.getElementById('portfolio-search');
  var listingCards = document.querySelectorAll('#listings-grid .listing-card');
  var emptyState = document.getElementById('portfolio-empty');
  var resetFilterBtn = document.getElementById('reset-portfolio-filter');
  var activeFilter = 'all';

  function applyHomePortfolioFilter() {
    if (listingCards.length === 0) return;
    var query = searchInput ? searchInput.value.trim().toLowerCase() : '';
    var visibleCount = 0;

    listingCards.forEach(function (card) {
      var category = card.getAttribute('data-category') || '';
      var searchable = (card.getAttribute('data-search') || '').toLowerCase();
      var matchesCategory = activeFilter === 'all' || category === activeFilter;
      var matchesQuery = !query || searchable.indexOf(query) !== -1;
      var show = matchesCategory && matchesQuery;

      card.hidden = !show;
      if (show) visibleCount += 1;
    });

    if (emptyState) {
      emptyState.hidden = visibleCount > 0;
    }
  }

  if (filterButtons.length > 0 && listingCards.length > 0) {
    filterButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        activeFilter = btn.getAttribute('data-filter') || 'all';
        filterButtons.forEach(function (other) {
          other.setAttribute('aria-pressed', String(other === btn));
        });
        applyHomePortfolioFilter();
      });
    });

    if (searchInput) {
      searchInput.addEventListener('input', applyHomePortfolioFilter);
    }

    if (resetFilterBtn) {
      resetFilterBtn.addEventListener('click', function () {
        activeFilter = 'all';
        if (searchInput) searchInput.value = '';
        filterButtons.forEach(function (btn) {
          btn.setAttribute('aria-pressed', String(btn.getAttribute('data-filter') === 'all'));
        });
        applyHomePortfolioFilter();
      });
    }
  }

  /* ------------------------------------------------------------------------
     5. Full Catalog Multi-Filter & Sort (/for-sale/)
     ------------------------------------------------------------------------ */
  var catalogGrid = document.getElementById('catalog-grid');
  var filterArea = document.getElementById('filter-area');
  var filterPrice = document.getElementById('filter-price');
  var filterRooms = document.getElementById('filter-rooms');
  var filterParking = document.getElementById('filter-parking');
  var filterType = document.getElementById('filter-type');
  var filterSort = document.getElementById('filter-sort');
  var catalogSearch = document.getElementById('catalog-search');
  var catalogCount = document.getElementById('catalog-count');
  var catalogEmpty = document.getElementById('catalog-empty');
  var catalogResetBtn = document.getElementById('catalog-reset-btn');
  var catalogEmptyResetBtn = document.getElementById('catalog-empty-reset-btn');

  function matchPriceRange(price, range) {
    if (!range || range === 'all') return true;
    if (range === 'under3000') return price < 3000;
    if (range === '3000to5000') return price >= 3000 && price <= 5000;
    if (range === '5000to8000') return price > 5000 && price <= 8000;
    if (range === 'over8000') return price > 8000;
    return true;
  }

  function applyCatalogFilters() {
    if (!catalogGrid) return;
    var cards = Array.prototype.slice.call(catalogGrid.querySelectorAll('.listing-card'));
    var areaVal = filterArea ? filterArea.value : 'all';
    var priceVal = filterPrice ? filterPrice.value : 'all';
    var roomsVal = filterRooms ? filterRooms.value : 'all';
    var parkingVal = filterParking ? filterParking.value : 'all';
    var typeVal = filterType ? filterType.value : 'all';
    var sortVal = filterSort ? filterSort.value : 'default';
    var queryVal = catalogSearch ? catalogSearch.value.trim().toLowerCase() : '';

    cards.sort(function (a, b) {
      var pa = Number(a.getAttribute('data-price') || 0);
      var pb = Number(b.getAttribute('data-price') || 0);
      var ia = Number(a.getAttribute('data-order') || 0);
      var ib = Number(b.getAttribute('data-order') || 0);
      if (sortVal === 'price-desc') return pb - pa;
      if (sortVal === 'price-asc') return pa - pb;
      return ia - ib;
    });

    var visible = 0;
    cards.forEach(function (card) {
      catalogGrid.appendChild(card);
      var cArea = card.getAttribute('data-area') || '';
      var cPrice = Number(card.getAttribute('data-price') || 0);
      var cRooms = Number(card.getAttribute('data-rooms') || 0);
      var cParking = card.getAttribute('data-parking') || '';
      var cType = card.getAttribute('data-type') || '';
      var cSearch = (card.getAttribute('data-search') || '').toLowerCase();

      var okArea = areaVal === 'all' || cArea === areaVal;
      var okPrice = matchPriceRange(cPrice, priceVal);
      var okRooms = roomsVal === 'all' || (roomsVal === '4+' ? cRooms >= 4 : String(cRooms) === roomsVal);
      var okParking = parkingVal === 'all' || cParking === parkingVal;
      var okType = typeVal === 'all' || cType === typeVal;
      var okQuery = !queryVal || cSearch.indexOf(queryVal) !== -1;

      var show = okArea && okPrice && okRooms && okParking && okType && okQuery;
      card.hidden = !show;
      if (show) visible += 1;
    });

    if (catalogCount) {
      catalogCount.textContent = '目前顯示 ' + visible + ' 件（共 ' + cards.length + ' 件在售物件）';
    }
    if (catalogEmpty) {
      catalogEmpty.hidden = visible > 0;
    }
  }

  function resetCatalogFilters() {
    if (filterArea) filterArea.value = 'all';
    if (filterPrice) filterPrice.value = 'all';
    if (filterRooms) filterRooms.value = 'all';
    if (filterParking) filterParking.value = 'all';
    if (filterType) filterType.value = 'all';
    if (filterSort) filterSort.value = 'default';
    if (catalogSearch) catalogSearch.value = '';
    applyCatalogFilters();
  }

  if (catalogGrid) {
    [filterArea, filterPrice, filterRooms, filterParking, filterType, filterSort].forEach(function (sel) {
      if (sel) sel.addEventListener('change', applyCatalogFilters);
    });
    if (catalogSearch) catalogSearch.addEventListener('input', applyCatalogFilters);
    if (catalogResetBtn) catalogResetBtn.addEventListener('click', resetCatalogFilters);
    if (catalogEmptyResetBtn) catalogEmptyResetBtn.addEventListener('click', resetCatalogFilters);
  }

  /* ------------------------------------------------------------------------
     6. Articles Index Filtering (/articles/)
     ------------------------------------------------------------------------ */
  var articlesGrid = document.getElementById('articles-grid');
  var articleFilterBtns = document.querySelectorAll('[data-article-filter]');
  var articleSearch = document.getElementById('article-search');
  var articleEmpty = document.getElementById('articles-empty');
  var articleResetBtn = document.getElementById('articles-reset-btn');
  var activeArticleCategory = 'all';

  function applyArticleFilters() {
    if (!articlesGrid) return;
    var cards = articlesGrid.querySelectorAll('.article-card');
    var query = articleSearch ? articleSearch.value.trim().toLowerCase() : '';
    var visible = 0;

    cards.forEach(function (card) {
      var cat = card.getAttribute('data-category') || '';
      var searchable = (card.getAttribute('data-search') || '').toLowerCase();
      var okCat = activeArticleCategory === 'all' || cat === activeArticleCategory;
      var okSearch = !query || searchable.indexOf(query) !== -1;
      var show = okCat && okSearch;
      card.hidden = !show;
      if (show) visible += 1;
    });

    if (articleEmpty) articleEmpty.hidden = visible > 0;
  }

  if (articlesGrid) {
    articleFilterBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        activeArticleCategory = btn.getAttribute('data-article-filter') || 'all';
        articleFilterBtns.forEach(function (other) {
          other.setAttribute('aria-pressed', String(other === btn));
        });
        applyArticleFilters();
      });
    });

    if (articleSearch) articleSearch.addEventListener('input', applyArticleFilters);

    if (articleResetBtn) {
      articleResetBtn.addEventListener('click', function () {
        activeArticleCategory = 'all';
        if (articleSearch) articleSearch.value = '';
        articleFilterBtns.forEach(function (btn) {
          btn.setAttribute('aria-pressed', String(btn.getAttribute('data-article-filter') === 'all'));
        });
        applyArticleFilters();
      });
    }
  }

  /* ------------------------------------------------------------------------
     7. Listing Photo Lightbox (/listings/<slug>/)
     ------------------------------------------------------------------------ */
  var lightboxDialog = document.getElementById('lightbox-dialog');
  var lightboxImg = document.getElementById('lightbox-img');
  var lightboxCounter = document.getElementById('lightbox-counter');
  var lightboxCaption = document.getElementById('lightbox-caption');
  var lightboxPrev = document.getElementById('lightbox-prev');
  var lightboxNext = document.getElementById('lightbox-next');
  var lightboxClose = document.getElementById('lightbox-close');
  var galleryTriggers = Array.prototype.slice.call(document.querySelectorAll('[data-lightbox-src]'));
  var lightboxIndex = 0;

  function renderLightboxItem(idx) {
    if (!galleryTriggers.length || !lightboxImg) return;
    lightboxIndex = (idx + galleryTriggers.length) % galleryTriggers.length;
    var target = galleryTriggers[lightboxIndex];
    var src = target.getAttribute('data-lightbox-src') || '';
    var caption = target.getAttribute('data-lightbox-caption') || '空間實景照片';
    lightboxImg.setAttribute('src', src);
    lightboxImg.setAttribute('alt', caption);
    if (lightboxCaption) lightboxCaption.textContent = caption;
    if (lightboxCounter) {
      var num = String(lightboxIndex + 1).padStart(2, '0');
      var total = String(galleryTriggers.length).padStart(2, '0');
      lightboxCounter.textContent = num + ' / ' + total;
    }
  }

  if (lightboxDialog && galleryTriggers.length > 0) {
    galleryTriggers.forEach(function (btn, idx) {
      btn.addEventListener('click', function () {
        renderLightboxItem(idx);
        if (typeof lightboxDialog.showModal === 'function') {
          lightboxDialog.showModal();
        } else {
          lightboxDialog.setAttribute('open', 'open');
        }
      });
    });

    if (lightboxPrev) {
      lightboxPrev.addEventListener('click', function () {
        renderLightboxItem(lightboxIndex - 1);
      });
    }

    if (lightboxNext) {
      lightboxNext.addEventListener('click', function () {
        renderLightboxItem(lightboxIndex + 1);
      });
    }

    if (lightboxClose) {
      lightboxClose.addEventListener('click', function () {
        if (typeof lightboxDialog.close === 'function') {
          lightboxDialog.close();
        } else {
          lightboxDialog.removeAttribute('open');
        }
      });
    }

    lightboxDialog.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowLeft') renderLightboxItem(lightboxIndex - 1);
      if (event.key === 'ArrowRight') renderLightboxItem(lightboxIndex + 1);
    });

    lightboxDialog.addEventListener('click', function (event) {
      var rect = lightboxDialog.getBoundingClientRect();
      var inside =
        rect.top <= event.clientY &&
        event.clientY <= rect.top + rect.height &&
        rect.left <= event.clientX &&
        event.clientX <= rect.left + rect.width;
      if (!inside && typeof lightboxDialog.close === 'function') {
        lightboxDialog.close();
      }
    });
  }

  /* ------------------------------------------------------------------------
     8. FAQ Accordion
     ------------------------------------------------------------------------ */
  var faqTriggers = document.querySelectorAll('.faq-trigger');

  faqTriggers.forEach(function (trigger) {
    trigger.addEventListener('click', function () {
      var item = trigger.closest('.faq-item');
      if (!item) return;
      var isOpen = item.classList.contains('is-open');
      item.classList.toggle('is-open', !isOpen);
      trigger.setAttribute('aria-expanded', String(!isOpen));
    });
  });

  /* ------------------------------------------------------------------------
     9. Confidential Valuation & Dual Sell/Buy Form (Home & /contact/)
     ------------------------------------------------------------------------ */
  var modeTabs = document.querySelectorAll('[data-consult-mode]');
  var modeField = document.getElementById('consult-mode-input');
  var locationLabel = document.getElementById('location-field-label');
  var goalSelect = document.getElementById('consult-goal');
  var externalFormLink = document.getElementById('result-official-form-link');

  var SELLER_GOOGLE_FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSfgd1Gr5Ier1Zw3FLSIcCSLkbBQtFWSE0MMMrSNYqtbVR_wrg/viewform';
  var BUYER_GOOGLE_FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSfwgAmoFwXzCyb_sa5NgNKXgEsrNvfC2p3hT3B3Zudo0klbyQ/viewform';

  if (modeTabs.length > 0) {
    modeTabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var mode = tab.getAttribute('data-consult-mode') || 'sell';
        modeTabs.forEach(function (other) {
          other.setAttribute('aria-selected', String(other === tab));
        });
        if (modeField) modeField.value = mode === 'buy' ? '預約買屋或賞屋需求' : '保密賣屋與資產評估';
        if (locationLabel) {
          locationLabel.textContent = mode === 'buy'
            ? '偏好的天母或台北路段與社區（必填）'
            : '物件路段或社區名稱（必填）';
        }
        if (goalSelect) {
          goalSelect.value = mode === 'buy' ? '預約一對一看屋與買方需求配對' : '高隱私不公開委託評估';
        }
        if (externalFormLink) {
          externalFormLink.setAttribute('href', mode === 'buy' ? BUYER_GOOGLE_FORM : SELLER_GOOGLE_FORM);
          externalFormLink.textContent = mode === 'buy' ? '官方買屋表單' : '官方賣屋表單';
        }
      });
    });
  }

  var form = document.getElementById('valuation-form');
  var formSkeleton = document.getElementById('form-skeleton');
  var formResult = document.getElementById('form-result');
  var formStatusError = document.getElementById('form-status-error');
  var summaryPreview = document.getElementById('summary-preview');
  var copySummaryBtn = document.getElementById('copy-summary-btn');
  var emailSubmitLink = document.getElementById('email-submit-link');
  var resetFormBtn = document.getElementById('reset-form-btn');

  function setFieldError(inputEl, errorEl, message) {
    if (!inputEl || !errorEl) return;
    if (message) {
      inputEl.setAttribute('aria-invalid', 'true');
      errorEl.textContent = message;
    } else {
      inputEl.removeAttribute('aria-invalid');
      errorEl.textContent = '';
    }
  }

  function validateContactValue(val) {
    var trimmed = val.trim();
    if (!trimmed) return false;
    var emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    var digits = trimmed.replace(/[\s()]/g, '');
    var phonePattern = /^\+?\d{8,15}$/;
    return emailPattern.test(trimmed) || phonePattern.test(digits);
  }

  if (form) {
    var ownerName = document.getElementById('owner-name');
    var ownerContact = document.getElementById('owner-contact');
    var propertyLocation = document.getElementById('property-location');
    var propertySize = document.getElementById('property-size');
    var consultGoal = document.getElementById('consult-goal');
    var propertyNotes = document.getElementById('property-notes');

    var errName = document.getElementById('error-owner-name');
    var errContact = document.getElementById('error-owner-contact');
    var errLocation = document.getElementById('error-property-location');

    [
      { input: ownerName, err: errName },
      { input: ownerContact, err: errContact },
      { input: propertyLocation, err: errLocation }
    ].forEach(function (pair) {
      if (!pair.input) return;
      pair.input.addEventListener('input', function () {
        setFieldError(pair.input, pair.err, '');
        if (formStatusError) formStatusError.hidden = true;
      });
    });

    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var hasError = false;

      if (!ownerName || !ownerName.value.trim()) {
        setFieldError(ownerName, errName, '請填寫您的稱謂，例如陳先生或林女士。');
        hasError = true;
      } else {
        setFieldError(ownerName, errName, '');
      }

      if (!ownerContact || !validateContactValue(ownerContact.value)) {
        setFieldError(
          ownerContact,
          errContact,
          '請輸入有效手機號碼或電子郵件地址，以便回覆保密簡報或看屋安排。'
        );
        hasError = true;
      } else {
        setFieldError(ownerContact, errContact, '');
      }

      if (!propertyLocation || !propertyLocation.value.trim()) {
        setFieldError(
          propertyLocation,
          errLocation,
          '請填寫約略路段或社區名稱即可，無須填入詳細門牌號。'
        );
        hasError = true;
      } else {
        setFieldError(propertyLocation, errLocation, '');
      }

      if (hasError) {
        if (formStatusError) {
          formStatusError.textContent = '請修正標示紅框的欄位後再送出預約。';
          formStatusError.hidden = false;
        }
        return;
      }

      if (formStatusError) formStatusError.hidden = true;

      var modeTitle = modeField && modeField.value ? modeField.value : '天母資產保密評估預約';
      var summaryLines = [
        '【' + modeTitle + '】',
        '貴賓稱謂：' + ownerName.value.trim(),
        '聯繫方式：' + ownerContact.value.trim(),
        '路段或社區：' + propertyLocation.value.trim(),
        '坪數級距：' + (propertySize ? propertySize.value : '尚未確認'),
        '諮詢需求：' + (consultGoal ? consultGoal.value : '資產行情保密試算'),
        '補充說明：' + (propertyNotes && propertyNotes.value.trim() ? propertyNotes.value.trim() : '無')
      ].join('\n');

      form.hidden = true;
      if (formSkeleton) formSkeleton.hidden = false;

      var delay = prefersReducedMotion ? 120 : 420;
      window.setTimeout(function () {
        if (formSkeleton) formSkeleton.hidden = true;
        if (summaryPreview) summaryPreview.textContent = summaryLines;
        if (emailSubmitLink) {
          var subject = encodeURIComponent(modeTitle + '：' + propertyLocation.value.trim());
          var body = encodeURIComponent(summaryLines);
          emailSubmitLink.setAttribute(
            'href',
            'mailto:story.cy.chien@sealproperty.com.tw?subject=' + subject + '&body=' + body
          );
        }
        if (formResult) formResult.hidden = false;
      }, delay);
    });

    if (copySummaryBtn && summaryPreview) {
      copySummaryBtn.addEventListener('click', function () {
        var text = summaryPreview.textContent || '';
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(function () {
            copySummaryBtn.textContent = '已複製預約摘要';
          }).catch(function () {
            copySummaryBtn.textContent = '請手動選取上方文字複製';
          });
        } else {
          copySummaryBtn.textContent = '請手動選取上方文字複製';
        }
      });
    }

    if (resetFormBtn) {
      resetFormBtn.addEventListener('click', function () {
        if (formResult) formResult.hidden = true;
        if (copySummaryBtn) copySummaryBtn.textContent = '複製預約摘要';
        form.reset();
        form.hidden = false;
        if (ownerName) ownerName.focus();
      });
    }
  }

  /* ------------------------------------------------------------------------
     10. Legal Modals & Cookie Notice (B10)
     ------------------------------------------------------------------------ */
  var legalDialog = document.getElementById('legal-dialog');
  var legalTitle = document.getElementById('legal-dialog-title');
  var legalBody = document.getElementById('legal-dialog-body');
  var closeDialogBtn = document.getElementById('legal-dialog-close');

  var legalContent = {
    privacy: {
      title: '隱私權保護與保密政策',
      paragraphs: [
        '圓璽不動產股份有限公司（中信房屋天母忠誠加盟店，以下簡稱本團隊）極為重視天母與雙北屋主之個人資料與資產隱私安全。',
        '您在預約免費保密評估所提供的稱謂、聯繫方式、路段或社區資訊，僅用於簡琛祐顧問為您製作專屬實價行情簡報、格局評估與約訪聯繫之用。未經您書面或明確同意，本團隊絕不會將您的門牌地址、屋主身分或聯絡資訊公開刊登、轉交第三方仲介或用於非經授權之行銷用途。',
        '若您需查詢、更正或請求刪除過往留存之評估聯絡資料，請來信至 story.cy.chien@sealproperty.com.tw 或致電 (02) 2875 6777 辦理。'
      ]
    },
    terms: {
      title: '服務條款與不動產資訊揭露聲明',
      paragraphs: [
        '本網站刊載之待售物件坪數、格局、車位、管理費與開價等資訊，均依不動產說明書及最新地政謄本登記為準；實價登錄參考數據則彙整自內政部不動產交易實價查詢服務網。',
        '網站內之稅務免稅額整理（例如 116 年遺產稅與贈與稅調整）及市場趨勢筆記僅供資產配置研究參考，實際稅負計算與不動產交易條件，應依主管機關最新公告及買賣雙方正式契約條款為準。',
        '法定經紀業資訊：圓璽不動產股份有限公司（中信房屋天母忠誠加盟店），統一編號 62159905，經紀人廖宜慈 (96)北縣字第001406號，營業員簡琛祐 (113)登字第460109號。'
      ]
    }
  };

  function openLegalModal(type) {
    if (!legalDialog || !legalTitle || !legalBody) return;
    var data = legalContent[type];
    if (!data) return;
    legalTitle.textContent = data.title;
    legalBody.innerHTML = '';
    data.paragraphs.forEach(function (text) {
      var p = document.createElement('p');
      p.className = 'body-3';
      p.textContent = text;
      legalBody.appendChild(p);
    });
    if (typeof legalDialog.showModal === 'function') {
      legalDialog.showModal();
    } else {
      legalDialog.setAttribute('open', 'open');
    }
  }

  document.querySelectorAll('[data-legal]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      openLegalModal(btn.getAttribute('data-legal'));
    });
  });

  if (closeDialogBtn && legalDialog) {
    closeDialogBtn.addEventListener('click', function () {
      if (typeof legalDialog.close === 'function') {
        legalDialog.close();
      } else {
        legalDialog.removeAttribute('open');
      }
    });

    legalDialog.addEventListener('click', function (event) {
      var rect = legalDialog.getBoundingClientRect();
      var clickedInside =
        rect.top <= event.clientY &&
        event.clientY <= rect.top + rect.height &&
        rect.left <= event.clientX &&
        event.clientX <= rect.left + rect.width;
      if (!clickedInside && typeof legalDialog.close === 'function') {
        legalDialog.close();
      }
    });
  }

  var cookieBanner = document.getElementById('cookie-banner');
  var cookieAccept = document.getElementById('cookie-accept');
  var cookieEssential = document.getElementById('cookie-essential');
  var COOKIE_KEY = 'tmyogurt_cookie_consent';

  if (cookieBanner) {
    var savedConsent = null;
    try {
      savedConsent = window.localStorage.getItem(COOKIE_KEY);
    } catch (e) {
      savedConsent = null;
    }

    if (!savedConsent) {
      cookieBanner.hidden = false;
    }

    var dismissCookie = function (value) {
      try {
        window.localStorage.setItem(COOKIE_KEY, value);
      } catch (e) {
        /* ignore storage failures */
      }
      cookieBanner.hidden = true;
    };

    if (cookieAccept) {
      cookieAccept.addEventListener('click', function () {
        dismissCookie('accepted');
      });
    }

    if (cookieEssential) {
      cookieEssential.addEventListener('click', function () {
        dismissCookie('essential');
      });
    }
  }
})();
