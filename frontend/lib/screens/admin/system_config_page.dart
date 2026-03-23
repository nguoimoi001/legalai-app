import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'dart:async';
import '../../core/theme/app_theme.dart';
import '../../services/api_service.dart';

class SystemConfigPage extends ConsumerStatefulWidget {
  const SystemConfigPage({super.key});

  @override
  ConsumerState<SystemConfigPage> createState() => _SystemConfigPageState();
}

class _SystemConfigPageState extends ConsumerState<SystemConfigPage> {
  Map<String, dynamic>? _config;
  Map<String, dynamic>? _health;
  bool _isLoading = true;
  bool _isSaving = false;
  bool _autoRefresh = false;
  Timer? _refreshTimer;
  
  String _selectedMode = 'local';
  final _groqKeyController = TextEditingController();
  final _ollamaUrlController = TextEditingController();
  bool _showGroqKey = false;

  @override
  void initState() {
    super.initState();
    _loadConfig();
  }

  @override
  void dispose() {
    _groqKeyController.dispose();
    _ollamaUrlController.dispose();
    _refreshTimer?.cancel();
    super.dispose();
  }

  Future<void> _loadConfig() async {
    setState(() => _isLoading = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      
      final results = await Future.wait([
        apiService.get('/api/admin/system/config'),
        apiService.get('/api/admin/system/health'),
      ]);
      
      setState(() {
        _config = results[0];
        _health = results[1];
        _selectedMode = _config?['llm_mode'] ?? 'local';
        _ollamaUrlController.text = _config?['ollama_url'] ?? 'http://localhost:11434';
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      _showError('Lỗi tải cấu hình: $e');
    }
  }

  void _toggleAutoRefresh() {
    setState(() => _autoRefresh = !_autoRefresh);
    
    if (_autoRefresh) {
      _refreshTimer = Timer.periodic(const Duration(seconds: 30), (_) => _loadConfig());
      _showSuccess('Bật auto-refresh (30s)');
    } else {
      _refreshTimer?.cancel();
      _showSuccess('Tắt auto-refresh');
    }
  }

  Future<void> _saveConfig() async {
    if (_selectedMode == 'cloud' && _groqKeyController.text.isEmpty) {
      _showError('Vui lòng nhập Groq API Key khi chọn Cloud mode!');
      return;
    }

    setState(() => _isSaving = true);
    try {
      final apiService = ref.read(apiServiceProvider);
      
      final formData = {
        'llm_mode': _selectedMode,
        if (_groqKeyController.text.isNotEmpty) 'groq_api_key': _groqKeyController.text,
      };
      
      final response = await apiService.postForm('/api/admin/system/config', formData);
      
      _showSuccess(response['message'] ?? 'Đã lưu cấu hình');
      
      if (response['restart_required'] == true) {
        _showRestartDialog();
      }
      
      _groqKeyController.clear();
      await Future.delayed(const Duration(seconds: 1));
      _loadConfig();
    } catch (e) {
      _showError('Lỗi lưu: $e');
    } finally {
      setState(() => _isSaving = false);
    }
  }

  void _showRestartDialog() {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Row(
          children: [
            Icon(Icons.restart_alt, color: Colors.orange),
            SizedBox(width: 12),
            Text('Cần Restart Server'),
          ],
        ),
        content: const Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Cấu hình đã được lưu vào file .env'),
            SizedBox(height: 12),
            Text('Để áp dụng thay đổi, cần restart backend server:'),
            SizedBox(height: 8),
            SelectableText('cd backend\npython main.py', style: TextStyle(fontFamily: 'monospace', fontSize: 12)),
          ],
        ),
        actions: [ElevatedButton(onPressed: () => Navigator.pop(ctx), child: const Text('OK'))],
      ),
    );
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg), backgroundColor: Colors.red));
  }

  void _showSuccess(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg), backgroundColor: Colors.green));
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) return const Center(child: CircularProgressIndicator());

    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Cấu hình hệ thống', style: Theme.of(context).textTheme.displaySmall),
                  const SizedBox(height: 4),
                  Text('Cấu hình LLM, API keys và monitoring', style: Theme.of(context).textTheme.bodyMedium),
                ],
              ),
              Row(
                children: [
                  OutlinedButton.icon(
                    onPressed: _toggleAutoRefresh,
                    icon: Icon(_autoRefresh ? Icons.pause : Icons.play_arrow, size: 18),
                    label: Text(_autoRefresh ? 'Tắt auto-refresh' : 'Bật auto-refresh'),
                    style: OutlinedButton.styleFrom(foregroundColor: _autoRefresh ? Colors.orange : null),
                  ),
                  const SizedBox(width: 8),
                  IconButton(icon: const Icon(Icons.refresh), onPressed: _loadConfig, tooltip: 'Làm mới'),
                ],
              ),
            ],
          ),
          const SizedBox(height: 24),
          _buildHealthSection(),
          const SizedBox(height: 24),
          _buildLLMModeSection(),
          const SizedBox(height: 24),
          if (_selectedMode == 'cloud') ...[_buildGroqConfigSection(), const SizedBox(height: 24)],
          if (_selectedMode == 'local') ...[_buildOllamaConfigSection(), const SizedBox(height: 24)],
          _buildVectorStoreSection(),
          const SizedBox(height: 24),
          _buildDatabaseSection(),
          const SizedBox(height: 32),
          Center(
            child: ElevatedButton.icon(
              onPressed: _isSaving ? null : _saveConfig,
              icon: _isSaving
                  ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                  : const Icon(Icons.save),
              label: Text(_isSaving ? 'Đang lưu...' : 'Lưu cấu hình'),
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(horizontal: 48, vertical: 16),
                textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildHealthSection() {
    final components = _health?['components'] as Map<String, dynamic>? ?? {};
    final overall = _health?['overall'] ?? false;
    final mode = _health?['mode'] ?? 'unknown';
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: (overall ? Colors.green : Colors.orange).withOpacity(0.1),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(overall ? Icons.check_circle : Icons.warning,
                      color: overall ? Colors.green : Colors.orange, size: 32),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text('System Health Check',
                          style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold)),
                      const SizedBox(height: 4),
                      Text('Mode: ${mode.toUpperCase()} • ${overall ? "All systems operational" : "Some issues detected"}',
                          style: Theme.of(context).textTheme.bodyMedium),
                    ],
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  decoration: BoxDecoration(
                    color: (overall ? Colors.green : Colors.orange).withOpacity(0.1),
                    borderRadius: BorderRadius.circular(20),
                    border: Border.all(color: overall ? Colors.green : Colors.orange),
                  ),
                  child: Text(overall ? 'HEALTHY' : 'ISSUES',
                      style: TextStyle(color: overall ? Colors.green : Colors.orange, fontWeight: FontWeight.bold, fontSize: 14)),
                ),
              ],
            ),
            const SizedBox(height: 20),
            const Divider(),
            const SizedBox(height: 16),
            Wrap(
              spacing: 16,
              runSpacing: 16,
              children: components.entries.map((e) => _buildComponentCard(e.key, e.value)).toList(),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildComponentCard(String name, String status) {
    Color color;
    IconData icon;
    
    if (status.contains('healthy') || status.contains('available') || status == 'ready') {
      color = Colors.green;
      icon = Icons.check_circle;
    } else if (status.contains('error') || status.contains('unavailable') || status.contains('not_')) {
      color = Colors.red;
      icon = Icons.error;
    } else {
      color = Colors.orange;
      icon = Icons.warning;
    }

    return Container(
      width: 200,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withOpacity(0.05),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(icon, color: color, size: 24),
              const SizedBox(width: 8),
              Expanded(child: Text(_formatComponentName(name), style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14))),
            ],
          ),
          const SizedBox(height: 8),
          Text(status, style: TextStyle(color: color, fontSize: 12, fontWeight: FontWeight.w500)),
        ],
      ),
    );
  }

  String _formatComponentName(String name) {
    switch (name) {
      case 'ollama': return 'Ollama Server';
      case 'groq_api': return 'Groq API';
      case 'llm_core': return 'LLM Core (Model 3)';
      case 'classifier': return 'Classifier (Model 4)';
      case 'vectorstore': return 'VectorStore (RAG)';
      default: return name;
    }
  }

  Widget _buildLLMModeSection() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.psychology, color: AppTheme.primaryColor, size: 28),
                const SizedBox(width: 12),
                Text('LLM Mode Configuration',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 8),
            Text('Chọn nguồn xử lý LLM cho hệ thống phân tích hợp đồng',
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(color: Colors.grey[600])),
            const SizedBox(height: 20),
            Container(
              decoration: BoxDecoration(
                border: Border.all(color: _selectedMode == 'local' ? AppTheme.primaryColor : Colors.grey[300]!, width: _selectedMode == 'local' ? 2 : 1),
                borderRadius: BorderRadius.circular(12),
              ),
              child: RadioListTile<String>(
                value: 'local',
                groupValue: _selectedMode,
                onChanged: (v) => setState(() => _selectedMode = v!),
                title: const Row(
                  children: [Icon(Icons.computer, size: 20), SizedBox(width: 8), Text('Local (Ollama)', style: TextStyle(fontWeight: FontWeight.w600))],
                ),
                subtitle: const Padding(padding: EdgeInsets.only(left: 28, top: 4), child: Text('Chạy trên máy chủ của bạn. Cần GPU tốt. Miễn phí 100%.')),
                secondary: _config?['ollama_status'] == 'healthy'
                    ? const Icon(Icons.check_circle, color: Colors.green, size: 28)
                    : const Icon(Icons.error, color: Colors.red, size: 28),
              ),
            ),
            const SizedBox(height: 12),
            Container(
              decoration: BoxDecoration(
                border: Border.all(color: _selectedMode == 'cloud' ? AppTheme.primaryColor : Colors.grey[300]!, width: _selectedMode == 'cloud' ? 2 : 1),
                borderRadius: BorderRadius.circular(12),
              ),
              child: RadioListTile<String>(
                value: 'cloud',
                groupValue: _selectedMode,
                onChanged: (v) => setState(() => _selectedMode = v!),
                title: const Row(
                  children: [Icon(Icons.cloud, size: 20), SizedBox(width: 8), Text('Cloud (Groq API)', style: TextStyle(fontWeight: FontWeight.w600))],
                ),
                subtitle: const Padding(padding: EdgeInsets.only(left: 28, top: 4), child: Text('Miễn phí 30 req/phút. Nhanh, không cần GPU. Cần API key.')),
                secondary: _config?['groq_status'] == 'healthy'
                    ? const Icon(Icons.check_circle, color: Colors.green, size: 28)
                    : _config?['groq_status'] == 'not_configured'
                        ? const Icon(Icons.settings, color: Colors.orange, size: 28)
                        : const Icon(Icons.error, color: Colors.red, size: 28),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildGroqConfigSection() {
    final isConfigured = _config?['groq_status'] == 'healthy';
    
    return Card(
      color: Colors.blue.shade50,
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.key, color: Colors.blue, size: 24),
                const SizedBox(width: 12),
                Text('Groq API Configuration', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 16),
            TextField(
              controller: _groqKeyController,
              decoration: InputDecoration(
                labelText: 'Groq API Key',
                hintText: 'gsk_...',
                helperText: 'Lấy API key miễn phí tại console.groq.com',
                prefixIcon: const Icon(Icons.vpn_key),
                suffixIcon: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    IconButton(
                      icon: Icon(_showGroqKey ? Icons.visibility_off : Icons.visibility),
                      onPressed: () => setState(() => _showGroqKey = !_showGroqKey),
                      tooltip: _showGroqKey ? 'Ẩn' : 'Hiện',
                    ),
                  ],
                ),
                border: const OutlineInputBorder(),
                filled: true,
                fillColor: Colors.white,
              ),
              obscureText: !_showGroqKey,
            ),
            const SizedBox(height: 16),
            if (isConfigured)
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.green.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.green),
                ),
                child: const Row(
                  children: [
                    Icon(Icons.check_circle, color: Colors.green, size: 20),
                    SizedBox(width: 12),
                    Expanded(child: Text('API Key đã cấu hình và hoạt động tốt', style: TextStyle(color: Colors.green, fontWeight: FontWeight.w500))),
                  ],
                ),
              )
            else
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.orange.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.orange),
                ),
                child: const Row(
                  children: [
                    Icon(Icons.info, color: Colors.orange, size: 20),
                    SizedBox(width: 12),
                    Expanded(child: Text('Chưa cấu hình API Key hoặc key không hợp lệ', style: TextStyle(color: Colors.orange, fontWeight: FontWeight.w500))),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildOllamaConfigSection() {
    final isHealthy = _config?['ollama_status'] == 'healthy';
    
    return Card(
      color: Colors.purple.shade50,
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.computer, color: Colors.purple, size: 24),
                const SizedBox(width: 12),
                Text('Ollama Configuration', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 16),
            TextField(
              controller: _ollamaUrlController,
              decoration: const InputDecoration(
                labelText: 'Ollama Server URL',
                hintText: 'http://localhost:11434',
                helperText: 'URL của Ollama server đang chạy',
                prefixIcon: Icon(Icons.link),
                border: OutlineInputBorder(),
                filled: true,
                fillColor: Colors.white,
              ),
              enabled: false,
            ),
            const SizedBox(height: 16),
            if (isHealthy)
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.green.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.green),
                ),
                child: const Row(
                  children: [
                    Icon(Icons.check_circle, color: Colors.green, size: 20),
                    SizedBox(width: 12),
                    Expanded(child: Text('Ollama server đang chạy và sẵn sàng', style: TextStyle(color: Colors.green, fontWeight: FontWeight.w500))),
                  ],
                ),
              )
            else
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.red.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.red),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Row(
                      children: [
                        Icon(Icons.error, color: Colors.red, size: 20),
                        SizedBox(width: 12),
                        Expanded(child: Text('Không kết nối được Ollama server', style: TextStyle(color: Colors.red, fontWeight: FontWeight.w500))),
                      ],
                    ),
                    const SizedBox(height: 8),
                    const Text('Khởi động Ollama server:', style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600)),
                    const SizedBox(height: 4),
                    const SelectableText('ollama serve', style: TextStyle(fontFamily: 'monospace', fontSize: 11)),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildVectorStoreSection() {
    final vsStatus = _config?['vectorstore_status'] ?? 'unknown';
    final docCount = _config?['vectorstore_doc_count'] ?? 0;
    final isReady = vsStatus == 'ready';
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.storage, color: isReady ? Colors.green : Colors.orange, size: 28),
                const SizedBox(width: 12),
                Text('VectorStore (RAG Knowledge Base)',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(child: _buildInfoTile('Trạng thái', isReady ? 'Sẵn sàng' : 'Chưa tạo', isReady ? Colors.green : Colors.orange)),
                const SizedBox(width: 16),
                Expanded(child: _buildInfoTile('Chunks ước tính', '~$docCount', AppTheme.primaryColor)),
              ],
            ),
            const SizedBox(height: 16),
            OutlinedButton.icon(
              onPressed: () => context.go('/admin/legal-docs'),
              icon: const Icon(Icons.folder_open, size: 18),
              label: const Text('Quản lý Văn bản Pháp luật'),
              style: OutlinedButton.styleFrom(padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12)),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildDatabaseSection() {
    final dbStatus = _config?['database_status'] ?? 'unknown';
    final isHealthy = dbStatus == 'healthy';
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.database, color: isHealthy ? Colors.green : Colors.red, size: 28),
                const SizedBox(width: 12),
                Text('Database (PostgreSQL)', style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold)),
              ],
            ),
            const SizedBox(height: 16),
            _buildInfoTile('Trạng thái', isHealthy ? 'Kết nối tốt' : 'Lỗi kết nối', isHealthy ? Colors.green : Colors.red),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoTile(String label, String value, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withOpacity(0.05),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color.withOpacity(0.2)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: TextStyle(fontSize: 12, color: Colors.grey[600], fontWeight: FontWeight.w500)),
          const SizedBox(height: 4),
          Text(value, style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: color)),
        ],
      ),
    );
  }
}
