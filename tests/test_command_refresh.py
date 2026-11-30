"""Dev refresh windows borrow, but never replace, the paired coordinator."""
from datetime import timedelta
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import AsyncMock, Mock, patch

ROOT=Path(__file__).parents[1];PACKAGE='dev_refresh_test'
package=types.ModuleType(PACKAGE);package.__path__=[str(ROOT/'custom_components/ocean_control_centre')];sys.modules[PACKAGE]=package
for name in ('homeassistant','homeassistant.core','homeassistant.exceptions','homeassistant.helpers','homeassistant.helpers.config_validation','homeassistant.helpers.entity_registry','homeassistant.helpers.event','homeassistant.helpers.service'):
    sys.modules.setdefault(name,types.ModuleType(name))
class HomeAssistantError(Exception):pass
sys.modules['homeassistant.core'].callback=lambda f:f
sys.modules['homeassistant.exceptions'].HomeAssistantError=HomeAssistantError
sys.modules['homeassistant.helpers.config_validation'].entity_id=lambda v:v
sys.modules['homeassistant.helpers.entity_registry'].async_get=Mock()
sys.modules['homeassistant.helpers.event'].async_call_later=Mock()
sys.modules['homeassistant.helpers.event'].async_track_time_interval=Mock()
sys.modules['homeassistant.helpers.service'].async_register_admin_service=Mock()
sys.modules['voluptuous']=types.SimpleNamespace(Schema=lambda v:v,Required=lambda v:v)
spec=importlib.util.spec_from_file_location(PACKAGE+'.command_refresh',ROOT/'custom_components/ocean_control_centre/command_refresh.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class RefreshTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.now=100.0;self.timers=[];self.intervals=[]
        def later(hass,delay,fn):
            t=types.SimpleNamespace(delay=delay,fn=fn,cancel=Mock());self.timers.append(t);return t.cancel
        def interval(hass,fn,delay):
            t=types.SimpleNamespace(delay=delay,fn=fn,cancel=Mock());self.intervals.append(t);return t.cancel
        for name,value in [('monotonic',lambda:self.now),('async_call_later',later),('async_track_time_interval',interval)]:
            p=patch.object(module,name,side_effect=value);p.start();self.addCleanup(p.stop)
        self.coordinator=types.SimpleNamespace(async_request_refresh=AsyncMock(),config_entry=types.SimpleNamespace(pref_disable_polling=False))
        self.hass=types.SimpleNamespace(data={'ocean_pulse':{'paired':self.coordinator}},services=types.SimpleNamespace(async_remove=Mock()))
        self.window=module.RefreshWindow(self.hass,self.coordinator)
    async def test_ten_second_refreshes_expire_at_120_and_do_not_modify_production(self):
        self.window.start();self.assertEqual(self.intervals[0].delay,timedelta(seconds=10));self.assertEqual(self.timers[0].delay,120)
        for elapsed in (10,20,110):self.now=100+elapsed;await self.window.tick(None)
        self.assertEqual(self.coordinator.async_request_refresh.await_count,3)
        self.now=220;self.timers[0].fn(None);self.intervals[0].cancel.assert_called_once()
        await self.window.tick(None);self.assertEqual(self.coordinator.async_request_refresh.await_count,3)
        self.assertIs(self.hass.data['ocean_pulse']['paired'],self.coordinator)
    async def test_extend_has_one_scheduler_and_rejects_stale_expiry(self):
        self.window.start();self.now=190;self.window.start();self.assertEqual(len(self.intervals),1)
        self.timers[0].cancel.assert_called_once();self.timers[0].fn(None);self.now=221;await self.window.tick(None)
        self.coordinator.async_request_refresh.assert_awaited_once()
    async def test_overlap_is_skipped_and_removed_production_stops_refreshing(self):
        self.window.start();self.window.inflight=True;await self.window.tick(None);self.coordinator.async_request_refresh.assert_not_awaited()
        self.window.inflight=False;self.hass.data['ocean_pulse'].clear();await self.window.tick(None);self.intervals[0].cancel.assert_called_once()
    async def test_errors_do_not_leave_an_inflight_lock_and_unload_cancels(self):
        self.window.start();self.coordinator.async_request_refresh.side_effect=RuntimeError('synthetic');await self.window.tick(None);self.assertFalse(self.window.inflight)
        self.hass.data[module._WINDOWS]={'paired':self.window};module.async_unload_command_refresh(self.hass);self.intervals[0].cancel.assert_called_once();self.hass.services.async_remove.assert_called_once()
    async def test_admin_service_uses_only_the_selected_production_coordinator(self):
        row=types.SimpleNamespace(entity_id='button.synthetic',platform='ocean_pulse',config_entry_id='paired')
        with patch.object(module.er,'async_get',return_value=types.SimpleNamespace(async_get=lambda _:row)),patch.object(module,'async_register_admin_service') as register:
            await module.async_register_command_refresh(self.hass);handler=register.call_args.args[3]
            await handler(types.SimpleNamespace(data={'entity_id':'button.synthetic'}));self.assertEqual(len(self.intervals),1)
            row.platform='other'
            with self.assertRaises(HomeAssistantError):await handler(types.SimpleNamespace(data={'entity_id':'button.synthetic'}))
    async def test_native_burst_support_is_used_without_a_second_scheduler(self):
        self.coordinator.async_begin_command_polling=Mock();row=types.SimpleNamespace(entity_id='switch.synthetic',platform='ocean_pulse',config_entry_id='paired')
        with patch.object(module.er,'async_get',return_value=types.SimpleNamespace(async_get=lambda _:row)),patch.object(module,'async_register_admin_service') as register:
            await module.async_register_command_refresh(self.hass);await register.call_args.args[3](types.SimpleNamespace(data={'entity_id':'switch.synthetic'}))
        self.coordinator.async_begin_command_polling.assert_called_once();self.assertEqual(self.intervals,[])
