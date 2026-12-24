/* A stand-in for the game's database, used only inside demo.html: every screen in the demo talks to one shared store
   in the demo page itself, so nothing here touches the real game. It copies the small part of Firebase the game uses. */
(function () {
  var hub = parent.__hub, me = window.name, qm = /:qm/.test(me);
  var wrap = function (path) { return {
    id: path.split("/").pop(), path: path,
    get: function () { return hub.lag().then(function () { return snap(path) }) },
    set: function (o, opt) { return opt && opt.merge ? hub.patch(path, ops(o, true), false, me) : hub.write(path, plain(o), false, me) },
    update: function (o) { return Object.keys(o).some(function (k) { return k.indexOf(".") > 0 || o[k] && o[k].__op }) ? hub.patch(path, ops(o, false), true, me) : hub.write(path, o, true, me) }, delete: function () { return hub.write(path, null, false, me) },
    onSnapshot: function (cb) { return hub.listen(path, function () { cb(snap(path)) }, me) } } };
  /* FieldValue and "a.b.c" updates, the way Firebase does them: small instructions, applied when the save lands */
  var FV = { arrayUnion: function () { return { __op: "add", v: [].slice.call(arguments) } }, arrayRemove: function () { return { __op: "rem", v: [].slice.call(arguments) } }, delete: function () { return { __op: "del" } }, serverTimestamp: function () { return Date.now() } };
  function ops(o, deep) { var r = []; (function go(x, at) { Object.keys(x).forEach(function (k) { var p = at.concat(deep ? [k] : k.split(".")), v = x[k]; if (v && v.__op) r.push([p, v.__op, v.v]); else if (deep && v && typeof v === "object" && !Array.isArray(v)) go(v, p); else r.push([p, "set", v]) }) })(o, []); return r }
  function plain(o) { var c = {}; Object.keys(o).forEach(function (k) { var v = o[k]; if (v && v.__op) { if (v.__op !== "del") c[k] = v.__op === "add" ? v.v : [] } else c[k] = v }); return c }
  var clone = function (o) { return o === undefined ? undefined : JSON.parse(JSON.stringify(o)) };
  function snap(path) { var d = clone(hub.data[path]); return { id: path.split("/").pop(), exists: d !== undefined && d !== null, data: function () { return clone(d) }, ref: wrap(path), metadata: { fromCache: false } } }
  function list(col) { var a = Object.keys(hub.data).filter(function (k) { return k.indexOf(col + "/") === 0 && hub.data[k] }).sort().map(snap); return { docs: a, size: a.length, metadata: { fromCache: false } } }
  var db = { settings: function () {}, doc: wrap, disableNetwork: function () { return Promise.resolve() }, enableNetwork: function () { return Promise.resolve() },
    collection: function (c) { var q = function (f) { return { get: function () { return hub.lag().then(function () { return f(list(c)) }) }, onSnapshot: function (a, b) { var cb = typeof a === "function" ? a : b; return hub.listen(c + "/", function () { cb(f(list(c))) }, me) } } }, r = q(function (l) { return l }); r.where = function (k, op, v) { return q(function (l) { var d = l.docs.filter(function (x) { return x.data()[k] === v }); return { docs: d, size: d.length, metadata: l.metadata } }) }; return r } };
  var user = { uid: me, isAnonymous: !qm, getIdToken: function () { return Promise.resolve("demo") } };
  var auth = { currentUser: user, onAuthStateChanged: function (cb) { setTimeout(function () { cb(user) }, 10) }, signInAnonymously: function () { return Promise.resolve() }, signInWithPopup: function () { return Promise.resolve() } };
  var A = function () { return auth }; A.GoogleAuthProvider = function () {};
  var F = function () { return db }; F.FieldValue = FV;
  window.firebase = { initializeApp: function () {}, auth: A, firestore: F };
  hub.join(me, window);
})();
