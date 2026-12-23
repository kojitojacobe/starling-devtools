// Native View: a cena 3D comum (câmera, luz, chão quadriculado, girar com o dedo ou o mouse).
var NV = globalThis.NV || (globalThis.NV = {});

NV.scene = (function () {
  "use strict";

  /** Uma cena que ocupa o `container` e roda até o `dispose()`. */
  function create(container) {
    var renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setClearColor(0x1e1f26);
    container.appendChild(renderer.domElement);

    var three = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(50, 1, 0.01, 200);
    camera.position.set(3, 2.5, 3);

    var controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 0.75, 0);
    controls.enableDamping = true;
    controls.update();

    three.add(new THREE.AmbientLight(0xffffff, 0.75));
    var sun = new THREE.DirectionalLight(0xffffff, 0.6);
    sun.position.set(3, 6, 2);
    three.add(sun);

    // Chão de 16x16 blocos, uma linha por bloco.
    var grid = new THREE.GridHelper(16, 16, 0x5a5d72, 0x3a3d4d);
    three.add(grid);

    var callbacks = [];
    var last = performance.now();
    var frame = 0;
    var alive = true;

    function resize() {
      var w = container.clientWidth || 1;
      var h = container.clientHeight || 1;
      renderer.setSize(w, h, false);
      renderer.domElement.style.width = w + "px";
      renderer.domElement.style.height = h + "px";
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
    var observer = new ResizeObserver(resize);
    observer.observe(container);
    resize();

    function loop(now) {
      if (!alive) return;
      var dt = Math.min((now - last) / 1000, 0.25);
      last = now;
      for (var i = 0; i < callbacks.length; i++) callbacks[i](dt);
      controls.update();
      renderer.render(three, camera);
      frame = requestAnimationFrame(loop);
    }
    frame = requestAnimationFrame(loop);

    return {
      three: three,
      camera: camera,
      controls: controls,
      add: function (obj) {
        three.add(obj);
      },
      /** Aponta a câmera para `obj`, vindo da direção `dir`, com ele inteiro na tela. */
      frame: function (obj, dir) {
        obj.updateMatrixWorld(true);
        var ball = new THREE.Box3().setFromObject(obj).getBoundingSphere(new THREE.Sphere());
        var narrow = Math.min(1, camera.aspect);
        var half = Math.atan(Math.tan(camera.fov * Math.PI / 360) * narrow);
        var away = Math.max(ball.radius, 0.1) / Math.sin(half) * 1.1;
        controls.target.copy(ball.center);
        camera.position.copy(ball.center).add(new THREE.Vector3(dir[0], dir[1], dir[2]).setLength(away));
        controls.update();
      },
      /** Fundo claro, para ver modelos escuros. */
      setLight: function (on) {
        renderer.setClearColor(on ? 0xb9c4d6 : 0x1e1f26);
      },
      onFrame: function (fn) {
        callbacks.push(fn);
      },
      dispose: function () {
        alive = false;
        cancelAnimationFrame(frame);
        observer.disconnect();
        controls.dispose();
        three.traverse(function (o) {
          if (o.geometry) o.geometry.dispose();
          if (o.material) {
            (Array.isArray(o.material) ? o.material : [o.material]).forEach(function (m) {
              if (m.map) m.map.dispose();
              m.dispose();
            });
          }
        });
        renderer.dispose();
        renderer.domElement.remove();
      },
    };
  }

  /** Uma textura do three.js sem filtro e sem mipmaps; `image` pode vir depois. */
  function pixelTexture(image) {
    var tex = new THREE.Texture();
    tex.magFilter = THREE.NearestFilter;
    tex.minFilter = THREE.NearestFilter;
    tex.generateMipmaps = false;
    if (image) {
      tex.image = image;
      tex.needsUpdate = true;
    }
    return tex;
  }

  /**
   * Uma textura pixelada (sem filtro e sem mipmaps) a partir dos bytes de um PNG. Volta na
   * hora; a imagem entra quando terminar de ler. `onError` recebe a falha de leitura; `onLoad`, o canvas com a imagem.
   */
  function loadTexture(png, onError, onLoad) {
    // A imagem só entra quando estiver lida: mudar o tamanho de uma textura já enviada à
    // placa de vídeo não funciona no WebGL.
    var tex = pixelTexture();
    createImageBitmap(new Blob([png], { type: "image/png" })).then(function (img) {
      var canvas = document.createElement("canvas");
      canvas.width = img.width;
      canvas.height = img.height;
      canvas.getContext("2d").drawImage(img, 0, 0);
      tex.image = canvas;
      tex.needsUpdate = true;
      if (onLoad) onLoad(canvas);
    }, function (e) {
      if (onError) onError(e);
    });
    return tex;
  }

  return { create: create, loadTexture: loadTexture, pixelTexture: pixelTexture };
})();

if (typeof module === "object") module.exports = NV.scene;
