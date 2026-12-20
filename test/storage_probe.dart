import 'dart:io';

import 'package:flutter/widgets.dart';
import 'package:path_provider/path_provider.dart';

import 'core/native.dart';
import 'remote/endpoint.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final host = LocalHost();
  final dir = await getApplicationSupportDirectory();
  final marker = File('${dir.path}/storage-stage');
  final sample = Endpoint.parse('https://example.invalid/#token=fixture')!;
  if (!host.canSave) exit(1);
  if (!await marker.exists()) {
    if ((await host.saved()).isNotEmpty) exit(2);
    await host.save([sample]);
    await marker.writeAsString('saved', flush: true);
    if (Platform.isAndroid) return;
    exit(0);
  }
  final saved = await host.saved();
  if (saved.length != 1 || saved.single.link != sample.link) {
    await marker.writeAsString('restore-failed', flush: true);
    exit(3);
  }
  await host.save([]);
  if ((await host.saved()).isNotEmpty) exit(4);
  await marker.writeAsString('verified', flush: true);
  exit(0);
}
