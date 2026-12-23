/* A stand-in for the game's database, used only inside demo.html: every screen in the demo talks to one shared store
   in the demo page itself, so nothing here touches the real game. It copies the small part of Firebase the game uses. */
(function () {
  var hub = parent.__hub, me = window.name, qm = /:qm/.test(me);
  var wrap = function (path) { return {
    id: path.split("/").pop(), path: path,
    get: function () { return hub.lag().then(function () { return snap(path) }) },
    set: function (o) { return hub.write(path, o, false, me) }, update: function (o) { return hub.write(path, o, true, me) }, delete: function () { return hub.write(path, null, false, me) },
    onSnapshot: function (cb) { return hub.listen(path, function () { cb(snap(path)) }, me) } } };
  var clone = function (o) { return o === undefined ? undefined : JSON.parse(JSON.stringify(o)) };
  function snap(path) { var d = clone(hub.data[path]); return { id: path.split("/").pop(), exists: d !== undefined && d !== null, data: function () { return clone(d) }, ref: wrap(path), metadata: { fromCache: false } } }
  function list(col) { var a = Object.keys(hub.data).filter(function (k) { return k.indexOf(col + "/") === 0 && hub.data[k] }).sort().map(snap); return { docs: a, size: a.length, metadata: { fromCache: false } } }
  var db = { settings: function () {}, doc: wrap, disableNetwork: function () { return Promise.resolve() }, enableNetwork: function () { return Promise.resolve() },
    collection: function (c) { return { get: function () { return hub.lag().then(function () { return list(c) }) }, onSnapshot: function (a, b) { var cb = typeof a === "function" ? a : b; return hub.listen(c + "/", function () { cb(list(c)) }, me) } } } };
  var user = { uid: me, isAnonymous: !qm, getIdToken: function () { return Promise.resolve("demo") } };
  var auth = { currentUser: user, onAuthStateChanged: function (cb) { setTimeout(function () { cb(user) }, 10) }, signInAnonymously: function () { return Promise.resolve() }, signInWithPopup: function () { return Promise.resolve() } };
  var A = function () { return auth }; A.GoogleAuthProvider = function () {};
  window.firebase = { initializeApp: function () {}, auth: A, firestore: function () { return db } };
  hub.join(me, window);
})();
