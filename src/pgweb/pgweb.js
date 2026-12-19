(pyodide, canvas) => {
  const audioContext = new AudioContext()
  const masterGain = audioContext.createGain()
  masterGain.connect(audioContext.destination)
  addEventListener('keydown', () => audioContext.resume())
  addEventListener('pointerdown', () => audioContext.resume())

  const voices = new Set()

  const stopVoice = (voice) => {
    voice.done = true
    voices.delete(voice)
    if (voice.source) voice.source.stop()
  }

  globalThis.pgAudio = {
    ctx: audioContext,

    load: (bytes) => {
      const sound = { buffer: null }
      sound.ready = audioContext.decodeAudioData(bytes.slice().buffer).then((buffer) => (sound.buffer = buffer))
      return sound
    },

    play: (sound, loops, volume, offset) => {
      const gain = audioContext.createGain()
      gain.gain.value = volume
      gain.connect(masterGain)
      const voice = { sound, gain, source: null, startTime: 0, done: false }
      voices.add(voice)
      sound.ready.then(() => {
        if (voice.done) return
        const source = audioContext.createBufferSource()
        source.buffer = sound.buffer
        source.loop = loops !== 0
        source.connect(gain)
        source.onended = () => {
          voice.done = true
          voices.delete(voice)
        }
        source.start(0, offset)
        if (loops > 0) source.stop(audioContext.currentTime + sound.buffer.duration * (loops + 1) - offset)
        voice.source = source
        voice.startTime = audioContext.currentTime - offset
      })
      return voice
    },

    stop: stopVoice,
    stopAll: () => [...voices].forEach(stopVoice),
    volume: (voice, value) => (voice.gain.gain.value = value),
    busy: (voice) => !voice.done,
    any: () => voices.size > 0,
    position: (voice) => (voice.source ? (audioContext.currentTime - voice.startTime) % voice.sound.buffer.duration : 0),
    length: (sound) => (sound.buffer ? sound.buffer.duration : 0),
  }

  const KEY_DOWN = 1
  const KEY_UP = 2
  const TEXT = 3
  const MOUSE_MOTION = 4
  const MOUSE_DOWN = 5
  const MOUSE_UP = 6
  const MOUSE_WHEEL = 7
  const MOUSE_RELATIVE = 8

  const scancodes = {
    Enter: 40, Escape: 41, Backspace: 42, Tab: 43, Space: 44, Minus: 45, Equal: 46,
    BracketLeft: 47, BracketRight: 48, Backslash: 49, Semicolon: 51, Quote: 52, Backquote: 53,
    Comma: 54, Period: 55, Slash: 56, CapsLock: 57, PrintScreen: 70, ScrollLock: 71, Pause: 72,
    Insert: 73, Home: 74, PageUp: 75, Delete: 76, End: 77, PageDown: 78,
    ArrowRight: 79, ArrowLeft: 80, ArrowDown: 81, ArrowUp: 82, NumLock: 83,
    NumpadDivide: 84, NumpadMultiply: 85, NumpadSubtract: 86, NumpadAdd: 87, NumpadEnter: 88,
    Numpad0: 98, NumpadDecimal: 99,
    ControlLeft: 224, ShiftLeft: 225, AltLeft: 226, MetaLeft: 227,
    ControlRight: 228, ShiftRight: 229, AltRight: 230, MetaRight: 231,
  }
  for (let i = 0; i < 26; i++) scancodes['Key' + String.fromCharCode(65 + i)] = 4 + i
  for (let i = 1; i < 10; i++) scancodes['Digit' + i] = 29 + i
  scancodes.Digit0 = 39
  for (let i = 1; i < 13; i++) scancodes['F' + i] = 57 + i
  for (let i = 1; i < 10; i++) scancodes['Numpad' + i] = 88 + i

  const mouseButtons = [1, 2, 3]

  const webinput = pyodide.pyimport('pygame.webinput')
  const queue = webinput.buffer()
  const state = webinput.state()
  const capacity = webinput.CAP

  const relativeMode = () => {
    const view = state.getBuffer('i32')
    const enabled = view.data[0] !== 0
    view.release()
    return enabled
  }

  const locked = () => document.pointerLockElement === canvas
  let restX = 0
  let restY = 0

  const push = (type, a, b = 0) => {
    const view = queue.getBuffer('i32')
    const events = view.data
    const count = events[0]
    if (count < capacity) {
      events[1 + count * 3] = type
      events[2 + count * 3] = a
      events[3 + count * 3] = b
      events[0] = count + 1
    }
    view.release()
  }

  const canvasPosition = (event) => {
    const rect = canvas.getBoundingClientRect()
    const scale = Math.min(rect.width / canvas.width, rect.height / canvas.height)
    const offsetX = (rect.width - canvas.width * scale) / 2
    const offsetY = (rect.height - canvas.height * scale) / 2
    const x = (event.clientX - rect.left - offsetX) / (canvas.width * scale)
    const y = (event.clientY - rect.top - offsetY) / (canvas.height * scale)
    return [Math.round(x * 65536), Math.round(y * 65536)]
  }

  const held = new Map()

  addEventListener('keydown', (event) => {
    if (event.code.startsWith('Arrow') || event.code === 'Space' || event.code === 'Tab') event.preventDefault()
    const scancode = scancodes[event.key] || scancodes[event.code]
    if (scancode) {
      held.set(event.code, scancode)
      push(KEY_DOWN, scancode)
    }
    if ([...event.key].length === 1 && !event.ctrlKey && !event.metaKey) push(TEXT, event.key.codePointAt(0))
  })

  addEventListener('keyup', (event) => {
    const scancode = held.get(event.code) || scancodes[event.key] || scancodes[event.code]
    held.delete(event.code)
    if (scancode) push(KEY_UP, scancode)
  })

  const releaseKeys = () => {
    held.forEach((scancode) => push(KEY_UP, scancode))
    held.clear()
  }

  addEventListener('blur', releaseKeys)
  document.addEventListener('visibilitychange', releaseKeys)

  canvas.style.touchAction = 'none'
  canvas.style.userSelect = 'none'
  canvas.style.webkitUserSelect = 'none'
  canvas.style.webkitTouchCallout = 'none'

  canvas.addEventListener('pointermove', (event) => {
    if (!event.isPrimary) return
    if (!relativeMode()) {
      if (locked()) document.exitPointerLock()
      push(MOUSE_MOTION, ...canvasPosition(event))
      return
    }
    if (!locked()) return
    restX += event.movementX
    restY += event.movementY
    const dx = Math.trunc(restX)
    const dy = Math.trunc(restY)
    restX -= dx
    restY -= dy
    if (dx || dy) push(MOUSE_RELATIVE, dx, dy)
  })

  canvas.addEventListener('pointerdown', (event) => {
    if (!event.isPrimary) return
    if (relativeMode() && !locked()) {
      canvas.requestPointerLock()
      return
    }
    if (!locked()) canvas.setPointerCapture(event.pointerId)
    if (!relativeMode()) push(MOUSE_MOTION, ...canvasPosition(event))
    push(MOUSE_DOWN, mouseButtons[event.button])
  })

  canvas.addEventListener('pointerup', (event) => {
    if (!event.isPrimary) return
    if (!relativeMode()) push(MOUSE_MOTION, ...canvasPosition(event))
    push(MOUSE_UP, mouseButtons[event.button])
  })

  canvas.addEventListener('pointercancel', (event) => {
    if (!event.isPrimary) return
    push(MOUSE_UP, 1)
  })

  canvas.addEventListener('contextmenu', (event) => event.preventDefault())

  canvas.addEventListener('wheel', (event) => {
    event.preventDefault()
    push(MOUSE_WHEEL, Math.sign(event.deltaX), -Math.sign(event.deltaY))
  }, { passive: false })
}
