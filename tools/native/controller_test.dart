import 'package:dynamic_color/dynamic_color.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:funclash/l10n/l10n.dart';
import 'package:funclash/views/controller.dart';
import 'package:funclash_controller/controller.dart';
import 'package:funclash_controller/remote/device.dart';
import 'package:funclash_controller/views/remote_panel.dart';
import 'package:material_ui/material_ui.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:shared_preferences_platform_interface/in_memory_shared_preferences_async.dart';
import 'package:shared_preferences_platform_interface/shared_preferences_async_platform_interface.dart';

void main() {
  testWidgets(
    'reopening the controller keeps one directory and no second local host',
    (tester) async {
      tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
        DynamicColorPlugin.channel,
        (_) async => null,
      );
      SharedPreferencesAsyncPlatform.instance =
          InMemorySharedPreferencesAsync.empty();
      PackageInfo.setMockInitialValues(
        appName: 'FunClash',
        packageName: 'com.farfarfun.funclash',
        version: '2.3.0',
        buildNumber: '1',
        buildSignature: '',
      );
      await tester.pumpWidget(
        MaterialApp(
          localizationsDelegates: const [AppLocalizations.delegate],
          supportedLocales: AppLocalizations.delegate.supportedLocales,
          home: Builder(
            builder: (context) => TextButton(
              onPressed: () => Navigator.of(context).push(
                MaterialPageRoute<void>(builder: (_) => const ControllerView()),
              ),
              child: const Text('Open'),
            ),
          ),
        ),
      );
      addTearDown(controllerSession.dispose);
      DeviceDirectory? firstDirectory;
      for (var i = 0; i < 2; i++) {
        await tester.tap(find.text('Open'));
        await tester.pump();
        await tester.pump(const Duration(seconds: 1));
        await tester.pump();
        expect(find.byType(RemotePanelView), findsOneWidget);
        expect(devices.supportsLocal, isFalse);
        expect(devices.embedded, isTrue);
        firstDirectory ??= devices;
        expect(devices, same(firstDirectory));
        await tester.tap(find.byTooltip('Close').first);
        await tester.pumpAndSettle();
        expect(find.text('Open'), findsOneWidget);
      }
    },
  );
}
