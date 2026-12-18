/* Gizli Resmi Tahmin Et - game logic.
   Classic script (no modules) so the page also works from file://. */
(function () {
  'use strict';

  var ROWS = 4;
  var MAX_COLS = 6;
  var PICS_DIR = 'img/pics/';
  var PHOTO_EXT = /\.(jpe?g|png|webp)$/i;
  var CONTROL_CHARS = /[\u0000-\u001f\u007f]/;
  var BOARD_URL = 'img/covers/board.png';
  var CARD_URLS = [];
  for (var i = 1; i <= ROWS * MAX_COLS; i++) {
    CARD_URLS.push('img/covers/' + (i < 10 ? '0' : '') + i + '.png');
  }

  var MSG_NO_PHOTOS = 'Henüz resim yok. img/pics klasörüne resim ekleyin.';
  var MSG_LOAD_FAILED = 'Resimler yüklenemedi.';

  var playfield = document.getElementById('playfield');
  var photoEl = document.getElementById('photo');
  var backdropEl = document.getElementById('photo-backdrop');
  var coversEl = document.getElementById('covers');
  var messageEl = document.getElementById('playfield-message');
  var newButton = document.getElementById('btn-new');
  var revealButton = document.getElementById('btn-reveal');
  var confirmEl = document.getElementById('confirm');
  var confirmYes = document.getElementById('confirm-yes');
  var confirmNo = document.getElementById('confirm-no');

  var photos = [];            // last good list of file names in img/pics/
  var listSource = null;      // 'server' once the nginx listing has worked
  var roundToken = 0;         // bumps on every new round; stale loads check it

  // No repeats until every photo has been shown. Page memory only: a reload starts fresh.
  var served = new Set();     // photos whose round started in this cycle
  var failed = new Set();     // photos that failed to load in this cycle
  var lastShown = null;       // never shown twice in a row (unless the pool has one photo)

  // ------------------------------------------------------------ photo pool

  function isPhotoName(name) {
    return typeof name === 'string' &&
      name.charAt(0) !== '.' &&
      name.indexOf('/') === -1 &&
      !CONTROL_CHARS.test(name) &&
      PHOTO_EXT.test(name);
  }

  function manifestList() {
    var list = window.PUZZLE_PHOTOS;
    return Array.isArray(list) ? list.filter(isPhotoName) : [];
  }

  // nginx JSON autoindex of img/pics/. Resolves to null when unavailable,
  // which is always the case on file:// (skipped so nothing is logged).
  function serverList() {
    if (location.protocol === 'file:' || typeof fetch !== 'function') {
      return Promise.resolve(null);
    }
    return fetch(PICS_DIR, { cache: 'no-store', headers: { Accept: 'application/json' } })
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (data) {
        if (!Array.isArray(data)) return null;
        return data
          .filter(function (entry) { return entry && entry.type === 'file'; })
          .map(function (entry) { return entry.name; })
          .filter(isPhotoName);
      })
      .catch(function () { return null; });
  }

  function refreshPhotos() {
    return serverList().then(function (list) {
      if (list) {
        photos = list;
        listSource = 'server';
      } else if (listSource !== 'server') {
        photos = manifestList();
      }
      // else: the listing worked before and failed now - keep the last good list.
    });
  }

  // ----------------------------------------------------------------- loading

  function loadImage(url) {
    return new Promise(function (resolve, reject) {
      var img = new Image();
      img.onload = function () { resolve(img); };
      img.onerror = function () { reject(new Error('Could not load ' + url)); };
      img.src = url;
    });
  }

  function settle(imgEl) {
    if (typeof imgEl.decode === 'function') {
      return imgEl.decode().catch(function () {});
    }
    return new Promise(function (resolve) {
      if (imgEl.complete) { resolve(); return; }
      imgEl.onload = imgEl.onerror = function () { resolve(); };
    });
  }

  // Warm the cache with every cover face so squares paint fully on first show.
  var coversReady = Promise.all(CARD_URLS.concat(BOARD_URL).map(function (url) {
    return loadImage(url).catch(function () {});
  }));

  // -------------------------------------------------------------------- grid

  function columnsFor(width, height) {
    if (!width || !height) return MAX_COLS;
    return Math.min(MAX_COLS, Math.max(1, Math.round(ROWS * width / height)));
  }

  function buildGrid(cols) {
    coversEl.style.setProperty('--cols', String(cols));
    coversEl.textContent = '';
    var frag = document.createDocumentFragment();
    for (var r = 0; r < ROWS; r++) {
      for (var c = 0; c < cols; c++) {
        var n = r * cols + c + 1;
        var square = document.createElement('button');
        square.type = 'button';
        square.className = 'cover';
        square.setAttribute('aria-label', 'Kare ' + n);
        if (cols === MAX_COLS) {
          square.style.backgroundImage = 'url("' + CARD_URLS[n - 1] + '")';
          square.style.backgroundSize = '100% 100%';
        } else {
          square.style.backgroundImage = 'url("' + BOARD_URL + '")';
          square.style.backgroundSize = (cols * 100) + '% ' + (ROWS * 100) + '%';
          square.style.backgroundPosition =
            (cols > 1 ? (c / (cols - 1)) * 100 : 0) + '% ' + (r / (ROWS - 1)) * 100 + '%';
        }
        frag.appendChild(square);
      }
    }
    coversEl.appendChild(frag);
  }

  function remainingCovers() {
    return coversEl.querySelectorAll('.cover:not(.is-gone)');
  }

  function showMessage(text) {
    coversEl.textContent = '';
    messageEl.textContent = text;
    messageEl.hidden = false;
  }

  // ------------------------------------------------------------------- round

  // Forget served/failed names that are no longer in the pool, so they
  // don't count toward finishing the cycle.
  function pruneToPool() {
    var pool = new Set(photos);
    [served, failed].forEach(function (set) {
      set.forEach(function (name) { if (!pool.has(name)) set.delete(name); });
    });
  }

  function startNewCycle() {
    served.clear();
    failed.clear();
  }

  // Unserved, not-failed photos; never the one just shown if there is any other.
  // (Within a cycle the last photo is already served, so this only bites when a
  // new cycle starts. If it is the only photo left that loads, it may repeat.)
  function unservedPhotos(exclude) {
    var list = photos.filter(function (name) {
      return !served.has(name) && !failed.has(name) && !exclude.has(name);
    });
    if (list.length > 1) {
      list = list.filter(function (name) { return name !== lastShown; });
    }
    return list;
  }

  function newRound() {
    var token = ++roundToken;
    playfield.classList.add('is-loading');
    messageEl.hidden = true;

    refreshPhotos().then(function () {
      if (token !== roundToken) return;
      if (!photos.length) {
        showMessage(MSG_NO_PHOTOS);
        return;
      }
      pruneToPool();

      var failedThisRound = new Set();
      var restartedThisRound = false;
      var triedLastShown = false;
      var candidates = unservedPhotos(failedThisRound);
      if (!candidates.length) {
        startNewCycle();
        restartedThisRound = true;
        candidates = unservedPhotos(failedThisRound);
      }
      tryNext();

      // Pick at random; if a file fails to load, skip it for the rest of the cycle.
      function tryNext() {
        if (token !== roundToken) return;
        if (!candidates.length && !restartedThisRound) {
          // Everything left in this cycle failed to load: begin the next cycle,
          // still skipping what failed just now.
          startNewCycle();
          failedThisRound.forEach(function (name) { failed.add(name); });
          restartedThisRound = true;
          candidates = unservedPhotos(failedThisRound);
        }
        if (!candidates.length && !triedLastShown && lastShown &&
            photos.indexOf(lastShown) !== -1 && !failedThisRound.has(lastShown)) {
          // Nothing else loads: repeating the last photo beats an error message.
          triedLastShown = true;
          candidates = [lastShown];
        }
        if (!candidates.length) {
          showMessage(MSG_LOAD_FAILED);
          return;
        }
        var name = candidates.splice(Math.floor(Math.random() * candidates.length), 1)[0];
        var url = PICS_DIR + encodeURIComponent(name);

        Promise.all([loadImage(url), coversReady]).then(function (results) {
          if (token !== roundToken) return;
          var img = results[0];
          served.add(name);
          lastShown = name;
          buildGrid(columnsFor(img.naturalWidth, img.naturalHeight));
          photoEl.src = url;
          backdropEl.src = url;
          return Promise.all([settle(photoEl), settle(backdropEl)]).then(function () {
            if (token !== roundToken) return;
            playfield.classList.remove('is-loading');
          });
        }, function () {
          failed.add(name);
          failedThisRound.add(name);
          tryNext();
        });
      }
    });
  }

  // ------------------------------------------------------------------ dialog

  function openDialog() {
    confirmEl.hidden = false;
    confirmNo.focus({ preventScroll: true });
  }

  function closeDialog() {
    confirmEl.hidden = true;
  }

  // ------------------------------------------------------------------ events

  coversEl.addEventListener('click', function (event) {
    var square = event.target.closest('.cover');
    if (square && !square.classList.contains('is-gone')) {
      square.classList.add('is-gone');
    }
  });

  newButton.addEventListener('click', newRound);

  revealButton.addEventListener('click', function () {
    if (playfield.classList.contains('is-loading')) return;
    if (!remainingCovers().length) return;
    openDialog();
  });

  confirmYes.addEventListener('click', function () {
    closeDialog();
    var left = remainingCovers();
    for (var k = 0; k < left.length; k++) left[k].classList.add('is-gone');
  });

  confirmNo.addEventListener('click', closeDialog);

  // Clicking outside the dialog counts as "Hayır".
  confirmEl.addEventListener('click', function (event) {
    if (event.target === confirmEl) closeDialog();
  });

  newRound();
})();
