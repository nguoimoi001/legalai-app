import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_web_plugins/flutter_web_plugins.dart';
import 'core/theme/app_theme.dart';
import 'core/router/app_router.dart';
import 'providers/theme_provider.dart';

void main() {
  // Use path-based URL strategy (no hash #)
  // This allows URLs like /upload instead of /#/upload
  setUrlStrategy(PathUrlStrategy());
  
  runApp(
    const ProviderScope(
      child: LegalAIApp(),
    ),
  );
}

class LegalAIApp extends ConsumerWidget {
  const LegalAIApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    // Luôn sử dụng router - không thay đổi widget tree khi auth load
    // Router sẽ handle redirect dựa trên auth state
    final router = ref.watch(routerProvider);
    final themeMode = ref.watch(themeProvider);
    
    return MaterialApp.router(
      title: 'LegalAI Contract Analyzer',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: themeMode,
      routerConfig: router,
    );
  }
}
