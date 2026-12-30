# Documentación original de test_shared_desktop.py.
"""Recorridos de escritorio sin cámara, foco ni entradas de Windows reales."""
# Importa timedelta desde datetime.
from datetime import timedelta
# Importa SimpleNamespace desde types.
from types import SimpleNamespace
# Importa TestCase, IsolatedAsyncioTestCase desde unittest.
from unittest import TestCase, IsolatedAsyncioTestCase
# Importa AsyncMock, Mock, patch desde unittest.mock.
from unittest.mock import AsyncMock, Mock, patch

# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Engine, palm_center desde application.controls.
from application.controls import Engine, palm_center
# Importa control_player desde application.desktop.lock_session.
from application.desktop.lock_session import control_player
# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots
# Importa detection desde tests.test_mouse_diagnostics.
from tests.test_mouse_diagnostics import detection


# frame — Crea una muestra de cámara con posturas controladas.
# Parámetro lp por defecto 'palm' → postura izquierda simulada.
# Parámetro rp por defecto 'palm' → postura derecha simulada.
# Parámetro lx por defecto 0.5 → coordenada horizontal de la mano izquierda.
# Parámetro rx por defecto 0.5 → coordenada horizontal de la mano derecha.
# Parámetro pinch por defecto False → separación entre las yemas.
# Llamadas directas según la ruta que se tome → detection, zip, hand_slots, palm_center.
# Retornos explícitos → sample.
def frame(lp='palm',rp='palm',lx=.5,rx=.5,pinch=False):
    # Llama a «detection» con «left ← lp, right ← rp». Asigna el resultado a «sample».
    sample=detection(lp,rp)
    # Recorre «zip(hand_slots(), (lx, rx))» y asigna cada elemento a «(slot, x)».
    for slot,x in zip(hand_slots(),(lx,rx)):
        # Entra en esta rama si se cumple «sample[3][slot]».
        if sample[3][slot]:
            # Lee de «sample[1]» la selección «slot». Asigna el resultado a «hand».
            hand=sample[1][slot]
            # Suma o incorpora «x - palm_center(hand)[0]» y actualiza «hand[:, 0]».
            hand[:,0]+=x-palm_center(hand)[0]
    # Entra en esta rama si se cumple «pinch».
    if pinch:
        # Lee de «sample[1]» la selección «hand_slots()[1]». Asigna el resultado a «hand».
        hand=sample[1][hand_slots()[1]]
        # Lee de «hand» la selección «20». Asigna el resultado a «hand[4]».
        hand[4]=hand[20]
    # Entrega «sample» al código que llamó a la función.
    return sample


# DesktopTests — Agrupa los casos que comprueban shared desktop.
# Hereda de TestCase.
# Métodos definidos aquí → setUp, step, hold, test_one_switch_per_contact_even_with_short_dropout,
# test_v_and_fist_cannot_trigger_the_switch, test_drag_ends_once_when_entering_hidden_arrows,
# test_keyboard_does_not_switch_while_typing, test_player_tracks_seek_and_pause_without_mouse,
# test_shortcut_returns_mouse_for_either_dominant_hand, test_hidden_session_keyboard_and_submode_restore.
class DesktopTests(TestCase):
    # DesktopTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine, self.cfg, self.mode, self.now.
    # Llamadas directas según la ruta que se tome → Engine, dict.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
        self.engine=Engine(None)
        # Crea un diccionario con «DEFAULTS, hidden=True». Asigna el resultado a «self.cfg».
        self.cfg=dict(DEFAULTS,hidden=True)
        # Asigna «'multimedia'» a «self.mode».
        self.mode='multimedia'
        # Asigna «0» a «self.now».
        self.now=0

    # DesktopTests.step — Avanza la simulación con una entrada controlada y recoge su efecto.
    # Parámetro dt por defecto 0.21 → interviene en «self.now+=dt».
    # Parámetro opts → interviene en
    # «events=self.engine.step(frame(**opts),self.now,(1920,1080),self.cfg,self.mode…».
    # Puede modificar self.now.
    # Llamadas directas según la ruta que se tome → self.engine.step, frame.
    # Retornos explícitos → events.
    def step(self,dt=.21,**opts):
        # Lee de «self.engine.step(frame(**opts), self.now, (1920, 1080), self.cfg,…» la selección «1». Asigna
        # el resultado a «events».
        events=self.engine.step(frame(**opts),self.now,(1920,1080),self.cfg,self.mode)[1]
        # Suma o incorpora «dt» y actualiza «self.now».
        self.now+=dt
        # Entrega «events» al código que llamó a la función.
        return events

    # DesktopTests.hold — Simula mantener el contacto durante varios fotogramas.
    # Parámetro opts → interviene en «return self.step(**opts)+self.step(**opts)».
    # Llamadas directas según la ruta que se tome → self.step.
    # Retornos explícitos → self.step(**opts) + self.step(**opts).
    def hold(self,**opts):
        # Entrega «self.step(**opts) + self.step(**opts)» al código que llamó a la función.
        return self.step(**opts)+self.step(**opts)

    # DesktopTests.test_one_switch_per_contact_even_with_short_dropout — Comprueba el siguiente
    # comportamiento. Un cambio por contacto con pérdida breve.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.mode.
    # Llamadas directas según la ruta que se tome → self.assertEqual, self.hold, self.step.
    # Al terminar normalmente devuelve None.
    def test_one_switch_per_contact_even_with_short_dropout(self):
        # Asigna «'mouse'» a «self.mode».
        self.mode='mouse'
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(pinch=True), [('enter_media',)]».
        self.assertEqual(self.hold(pinch=True),[('enter_media',)])
        # Asigna «'multimedia'» a «self.mode».
        self.mode='multimedia'
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(pinch=True), []».
        self.assertEqual(self.hold(pinch=True),[])
        # Llama a «self.step» con «dt ← 0.05, rp=None».
        self.step(.05,rp=None)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(pinch=True), []».
        self.assertEqual(self.hold(pinch=True),[])
        # Recorre «('arrows', 'player', 'levels')» y asigna cada elemento a «sub».
        for sub in ('arrows','player','levels'):
            # Llama a «self.step» sin pasar argumentos.
            self.step()
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.hold(pinch=True), [('submode', sub)]».
            self.assertEqual(self.hold(pinch=True),[('submode',sub)])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.hold(pinch=True), []».
            self.assertEqual(self.hold(pinch=True),[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step()[0][0], 'move'».
        self.assertEqual(self.step()[0][0],'move')

    # DesktopTests.test_v_and_fist_cannot_trigger_the_switch — Comprueba el siguiente comportamiento. V y puño
    # sin cambio accidental.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.engine.media.select, self.assertEqual, self.hold.
    # Al terminar normalmente devuelve None.
    def test_v_and_fist_cannot_trigger_the_switch(self):
        # Llama a «self.engine.media.select» con «'arrows'».
        self.engine.media.select('arrows')
        # Recorre «('v', 'fist')» y asigna cada elemento a «shape».
        for shape in ('v','fist'):
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.hold(lp=None, rp=shape, pinch=True), []».
            self.assertEqual(self.hold(lp=None,rp=shape,pinch=True),[])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.engine.media.sub, 'arrows'».
            self.assertEqual(self.engine.media.sub,'arrows')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(rp='v', pinch=True), []».
        self.assertEqual(self.hold(rp='v',pinch=True),[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(rp='v', pinch=True, lx=0.85), [('navigate', 'app_right')]».
        self.assertEqual(self.hold(rp='v',pinch=True,lx=.85),[('navigate','app_right')])

    # DesktopTests.test_drag_ends_once_when_entering_hidden_arrows — Comprueba el siguiente comportamiento.
    # Liberación única al entrar a Flechas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.engine.media.select, self.cfg.update, self.hold,
    # self.assertIn, self.assertEqual, self.step.
    # Al terminar normalmente devuelve None.
    def test_drag_ends_once_when_entering_hidden_arrows(self):
        # Llama a «self.engine.media.select» con «'arrows'».
        self.engine.media.select('arrows')
        # Actualiza los campos de «self.cfg» con «hidden=False, mouse_backend='ink'». Llamadas de esta línea →
        # self.cfg.update(hidden=False, mouse_backend='ink').
        self.cfg.update(hidden=False,mouse_backend='ink')
        # Llama a «self.hold» sin pasar argumentos.
        self.hold()
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('down',),
        # self.hold(lp='fist')».
        self.assertIn(('down',),self.hold(lp='fist'))
        # Asigna «True» a «self.cfg['hidden']».
        self.cfg['hidden']=True
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(lp='fist'), [('up',)]».
        self.assertEqual(self.hold(lp='fist'),[('up',)])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.hold(),
        # []».
        self.assertEqual(self.hold(),[])
        # Asigna «False» a «self.cfg['hidden']».
        self.cfg['hidden']=False
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step()[0][0], 'move'».
        self.assertEqual(self.step()[0][0],'move')

    # DesktopTests.test_keyboard_does_not_switch_while_typing — Comprueba el siguiente comportamiento. Teclado
    # sin cambio de submodo al escribir.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.mode.
    # Llamadas directas según la ruta que se tome → self.assertTrue, all, self.hold, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_keyboard_does_not_switch_while_typing(self):
        # Asigna «'keyboard'» a «self.mode».
        self.mode='keyboard'
        # Asigna «True» a «self.cfg['keyboard_open']».
        self.cfg['keyboard_open']=True
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «all((e[0] == 'move' for e in
        # self.hold(pinch=…».
        self.assertTrue(all(e[0]=='move' for e in self.hold(pinch=True)))
        # Asigna «False» a «self.cfg['keyboard_open']».
        self.cfg['keyboard_open']=False
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(pinch=True), [('enter_media',)]».
        self.assertEqual(self.hold(pinch=True),[('enter_media',)])

    # DesktopTests.test_player_tracks_seek_and_pause_without_mouse — Comprueba el siguiente comportamiento.
    # Reproducción sin mover el cursor.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.engine.media.select, self.assertEqual, self.hold,
    # self.step.
    # Al terminar normalmente devuelve None.
    def test_player_tracks_seek_and_pause_without_mouse(self):
        # Llama a «self.engine.media.select» con «'player'».
        self.engine.media.select('player')
        # Recorre «[({'lx': 0.1}, 'prev'), ({'lx': 0.8}, 'next'), ({'rx': 0.1}, 'rewind'), ({'rx': 0.9}, '…» y
        # asigna cada elemento a «(args, name)».
        for args,name in [({'lx':.1},'prev'),({'lx':.8},'next'),({'rx':.1},'rewind'),({'rx':.9},'forward')]:
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.hold(), []».
            self.assertEqual(self.hold(),[])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.hold(**args), [('transport', name)]».
            self.assertEqual(self.hold(**args),[('transport',name)])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.hold(**args), []».
            self.assertEqual(self.hold(**args),[])
        # Llama a «self.hold» sin pasar argumentos.
        self.hold()
        # Llama a «self.step» con «dt ← 0.05, lp='index'».
        self.step(.05,lp='index')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(lp='fist'), [('transport', 'play')]».
        self.assertEqual(self.hold(lp='fist'),[('transport','play')])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(lp='fist'), []».
        self.assertEqual(self.hold(lp='fist'),[])
        # Llama a «self.hold» sin pasar argumentos.
        self.hold()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(lp='fist', lx=0.2), []».
        self.assertEqual(self.hold(lp='fist',lx=.2),[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.hold(lp='fist'), []».
        self.assertEqual(self.hold(lp='fist'),[])

    # DesktopTests.test_shortcut_returns_mouse_for_either_dominant_hand — Comprueba el siguiente
    # comportamiento. Retorno al mouse con ambas dominancias.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.mode, self.engine.
    # Llamadas directas según la ruta que se tome → Engine, self.engine.media.select, Mock, dict,
    # self.assertEqual, self.step.
    # Al terminar normalmente devuelve None.
    def test_shortcut_returns_mouse_for_either_dominant_hand(self):
        # Recorre «('left', 'right')» y asigna cada elemento a «dominant».
        for dominant in ('left','right'):
            # Recorre «('arrows', 'player')» y asigna cada elemento a «sub».
            for sub in ('arrows','player'):
                # Asigna «'multimedia'» a «self.mode».
                self.mode='multimedia'
                # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
                self.engine=Engine(None)
                # Llama a «self.engine.media.select» con «sub».
                self.engine.media.select(sub)
                # Asigna a «self.cfg['dominant']» la referencia actual de «dominant».
                self.cfg['dominant']=dominant
                # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «self.engine.shortcut_model».
                self.engine.shortcut_model=Mock()
                # Asigna «'M'» a «self.engine.shortcut_model.predict.return_value.label».
                self.engine.shortcut_model.predict.return_value.label='M'
                # Elige «dict(lp='v', rp='fist')» si se cumple «dominant == 'right'» y en otro caso usa
                # «dict(lp='fist', rp='v')». Asigna el resultado a «poses».
                poses=dict(lp='v',rp='fist') if dominant=='right' else dict(lp='fist',rp='v')
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «self.step(0.48, **poses) + self.step(**poses), [('command', 'mode:mouse')]».
                self.assertEqual(self.step(.48,**poses)+self.step(**poses),[('command','mode:mouse')])
                # Asigna «'mouse'» a «self.mode».
                self.mode='mouse'
                # Llama a «self.step» con «dt ← 0.3».
                self.step(.30)
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «self.step()[0][0], 'move'».
                self.assertEqual(self.step()[0][0],'move')

    # DesktopTests.test_hidden_session_keyboard_and_submode_restore — Comprueba el siguiente comportamiento.
    # Restauración del submodo y teclado oculto.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → patch, self.addCleanup, p.start, dict, Session, Mock,
    # s.select, s.engine.toggle_media, s.command, s.tick, self.assertIn, self.assertTrue, s.dispatch,
    # self.assertEqual, self.assertIsNone, s.engine.snapshot, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_hidden_session_keyboard_and_submode_restore(self):
        # Recorre «('GlobalHotkeys', 'Announcer', 'Levels', 'edge', 'desktop_state', 'load_settings')» y
        # asigna cada elemento a «name».
        for name in ('GlobalHotkeys','Announcer','Levels','edge','desktop_state','load_settings'):
            # Llama a «patch» con «'app.bridge.' + name». Asigna el resultado a «p».
            p=patch('app.bridge.'+name)
            # Llama a «self.addCleanup» con «p.stop».
            self.addCleanup(p.stop)
            # Llama a «p.start» sin pasar argumentos. Asigna el resultado a «mock».
            mock=p.start()
            # Entra en esta rama si se cumple «name == 'load_settings'». Crea un diccionario con «DEFAULTS,
            # keyboard_auto=False». Asigna el resultado a «mock.return_value».
            if name=='load_settings':mock.return_value=dict(DEFAULTS,keyboard_auto=False)
            # Entra en esta rama si se cumple «name == 'desktop_state'». Asigna «'desktop'» a
            # «mock.return_value».
            if name=='desktop_state':mock.return_value='desktop'
            # Entra en esta rama si se cumple «name == 'edge'». Asigna «False» a «mock.return_value».
            if name=='edge':mock.return_value=False
        # Usa «patch('app.bridge.Session.transport')» durante el bloque y ejecuta su salida incluso si hay un
        # error.
        with patch('app.bridge.Session.transport'),patch('application.desktop.keyboard_dock.KeyboardDock.poll'):
            # Llama a «Session» con «deliver ← Mock()». Asigna el resultado a «s».
            s=Session(Mock())
            # Llama a «s.select» con «'multimedia'».
            s.select('multimedia')
            # Llama a «s.engine.toggle_media» con «'player'».
            s.engine.toggle_media('player')
            # Llama a «s.command» con «'toggle_window'».
            s.command('toggle_window')
            # Llama a «s.tick» con «1».
            s.tick(1)
            # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «'navigation',
            # s.last_windows».
            self.assertIn('navigation',s.last_windows)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «s.keyboard.folded».
            self.assertTrue(s.keyboard.folded)
            # Llama a «s.dispatch» con «('command', 'mode:mouse')».
            s.dispatch(('command','mode:mouse'))
            # Llama a «s.tick» con «2».
            s.tick(2)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.last_windows, {'keyboard'}».
            self.assertEqual(s.last_windows,{'keyboard'})
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.engine.mode, 'mouse'».
            self.assertEqual(s.engine.mode,'mouse')
            # Llama a «s.dispatch» con «('keyboard_click', (0.5, 0.5), (1920, 1080))».
            s.dispatch(('keyboard_click',(.5,.5),(1920,1080)))
            # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.keyboard.click».
            self.assertIsNone(s.keyboard.click)
            # Llama a «s.dispatch» con «('command', 'mode:multimedia')».
            s.dispatch(('command','mode:multimedia'))
            # Llama a «s.tick» con «3».
            s.tick(3)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.engine.snapshot()['sub'], 'player'».
            self.assertEqual(s.engine.snapshot()['sub'],'player')
            # Llama a «s.dispatch» con «('command', 'mode:keyboard')».
            s.dispatch(('command','mode:keyboard'))
            # Llama a «s.tick» con «4».
            s.tick(4)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.last_windows, {'keyboard'}».
            self.assertEqual(s.last_windows,{'keyboard'})
            # Exige que la condición sea verdadera mediante «self.assertTrue» con
            # «s.engine.settings['keyboard_open']».
            self.assertTrue(s.engine.settings['keyboard_open'])
            # Llama a «s.dispatch» con «{'op': 'fold_keyboard'}».
            s.dispatch({'op':'fold_keyboard'})
            # Llama a «s.tick» con «5».
            s.tick(5)
            # Exige que la condición sea falsa mediante «self.assertFalse» con
            # «s.engine.settings['keyboard_open']».
            self.assertFalse(s.engine.settings['keyboard_open'])
            # Llama a «s.dispatch» con «{'op': 'open_keyboard'}».
            s.dispatch({'op':'open_keyboard'})
            # Llama a «s.tick» con «6».
            s.tick(6)
            # Exige que la condición sea falsa mediante «self.assertFalse» con «s.keyboard.folded».
            self.assertFalse(s.keyboard.folded)
            # Llama a «s.command» con «'pause'».
            s.command('pause')
            # Llama a «s.tick» con «7».
            s.tick(7)
            # Exige que la condición sea falsa mediante «self.assertFalse» con «s.last_windows».
            self.assertFalse(s.last_windows)


# PlayerTests — Agrupa los casos que comprueban shared desktop.
# Hereda de IsolatedAsyncioTestCase.
# Métodos definidos aquí → setUp, test_routes_only_to_chosen_player,
# test_seek_respects_capability_and_duration.
class PlayerTests(IsolatedAsyncioTestCase):
    # PlayerTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.browser, self.music, self.manager.
    # Llamadas directas según la ruta que se tome → Mock, AsyncMock.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Llama a «Mock» con «source_app_user_model_id='Chrome'». Asigna el resultado a «self.browser».
        self.browser=Mock(source_app_user_model_id='Chrome')
        # Llama a «Mock» con «source_app_user_model_id='Spotify'». Asigna el resultado a «self.music».
        self.music=Mock(source_app_user_model_id='Spotify')
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «mgr».
        mgr=Mock()
        # Asigna a «mgr.get_current_session.return_value» la referencia actual de «self.browser».
        mgr.get_current_session.return_value=self.browser
        # Usa «[self.browser, self.music, self.browser]». Asigna el resultado a
        # «mgr.get_sessions.return_value».
        mgr.get_sessions.return_value=[self.browser,self.music,self.browser]
        # Llama a «Mock» con «request_async=AsyncMock(return_value=mgr)». Asigna el resultado a
        # «self.manager».
        self.manager=Mock(request_async=AsyncMock(return_value=mgr))

    # PlayerTests.test_routes_only_to_chosen_player — Comprueba el siguiente comportamiento. Control exclusivo
    # del reproductor elegido.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → AsyncMock, self.assertEqual, control_player,
    # self.assertTrue, self.assertFalse, self.music.try_skip_next_async.assert_awaited_once,
    # self.browser.try_skip_next_async.assert_not_called.
    # Al terminar normalmente devuelve None.
    # Se ejecuta como corrutina cuando el llamador la espera o la programa.
    async def test_routes_only_to_chosen_player(self):
        # Llama a «AsyncMock» con «return_value=True». Asigna el resultado a «self.music.try_skip_next_async».
        self.music.try_skip_next_async=AsyncMock(return_value=True)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «await
        # control_player(self.manager, 'list', la…, ['Chrome', 'Spotify']».
        self.assertEqual(await control_player(self.manager,'list',lambda:True),['Chrome','Spotify'])
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «await
        # control_player(self.manager, 'next', la…».
        self.assertTrue(await control_player(self.manager,'next',lambda:True,'Spotify'))
        # Exige que la condición sea falsa mediante «self.assertFalse» con «await control_player(self.manager,
        # 'next', la…».
        self.assertFalse(await control_player(self.manager,'next',lambda:True,'Closed'))
        # Exige que la condición sea falsa mediante «self.assertFalse» con «await control_player(self.manager,
        # 'next', la…».
        self.assertFalse(await control_player(self.manager,'next',lambda:False,'Spotify'))
        # Llama a «self.music.try_skip_next_async.assert_awaited_once» sin pasar argumentos.
        self.music.try_skip_next_async.assert_awaited_once()
        # Llama a «self.browser.try_skip_next_async.assert_not_called» sin pasar argumentos.
        self.browser.try_skip_next_async.assert_not_called()

    # PlayerTests.test_seek_respects_capability_and_duration — Comprueba el siguiente comportamiento. Avance
    # limitado por duración y capacidades.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → SimpleNamespace, timedelta, AsyncMock, self.assertTrue,
    # control_player, seek.assert_awaited_with, self.assertFalse, self.assertEqual.
    # Al terminar normalmente devuelve None.
    # Se ejecuta como corrutina cuando el llamador la espera o la programa.
    async def test_seek_respects_capability_and_duration(self):
        # Asigna a «info» la referencia actual de «self.music.get_playback_info.return_value».
        info=self.music.get_playback_info.return_value
        # Asigna «5» a «info.playback_status».
        info.playback_status=5
        # Asigna «True» a «info.controls.is_playback_position_enabled».
        info.controls.is_playback_position_enabled=True
        # Llama a «SimpleNamespace» con «position=timedelta(seconds=95), min_seek_time=timedelta(),
        # start_time=timedelta(), max_seek_time=timedelta(seconds=100), end_time=timedelta(seconds=100)».
        # Asigna el resultado a «self.music.get_timeline_properties.return_value».
        self.music.get_timeline_properties.return_value=SimpleNamespace(
            # Pasa el argumento start_time = «timedelta()» a «SimpleNamespace».
            position=timedelta(seconds=95),min_seek_time=timedelta(),start_time=timedelta(),
            # Pasa el argumento end_time = «timedelta(seconds=100)» a «SimpleNamespace».
            max_seek_time=timedelta(seconds=100),end_time=timedelta(seconds=100))
        # Llama a «AsyncMock» con «return_value=True». Asigna el resultado a «seek» y
        # «self.music.try_change_playback_position_async».
        seek=self.music.try_change_playback_position_async=AsyncMock(return_value=True)
        # Recorre «[('forward', 100), ('rewind', 85)]» y asigna cada elemento a «(cmd, seconds)».
        for cmd,seconds in [('forward',100),('rewind',85)]:
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «await
            # control_player(self.manager, cmd, lambd…».
            self.assertTrue(await control_player(self.manager,cmd,lambda:True,'Spotify'))
            # Llama a «seek.assert_awaited_with» con «seconds * 10000000».
            seek.assert_awaited_with(seconds*10_000_000)
        # Asigna «False» a «info.controls.is_playback_position_enabled».
        info.controls.is_playback_position_enabled=False
        # Exige que la condición sea falsa mediante «self.assertFalse» con «await control_player(self.manager,
        # 'forward',…».
        self.assertFalse(await control_player(self.manager,'forward',lambda:True,'Spotify'))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «seek.await_count, 2».
        self.assertEqual(seek.await_count,2)
