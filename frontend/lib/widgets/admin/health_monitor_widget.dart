import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../services/api_service.dart';

class HealthMonitorWidget extends ConsumerStatefulWidget {
  final Duration refreshInterval;

  const HealthMonitorWidget({
    super.key,
    this.refreshInterval = const Duration(seconds: 30),
  });

  @override
  ConsumerState<HealthMonitorWidget> createState() => _HealthMonitorWidgetState();
}

class _HealthMonitorWidgetState extends ConsumerState<HealthMonitorWidget> {
  Timer? _healthCheckTimer;
  bool _autoRefresh = false;
  bool _isLoading = false;
  Map<String, dynamic>? _healthData;
  String? _error;
  DateTime? _lastCheck;

  @override
  void initState() {
    super.initState();
    // Load initial health data
    _checkHealth();
  }

  @override
  void dispose() {
    _stopAutoRefresh();
    super.dispose();
  }

  void _startAutoRefresh() {
    if (_healthCheckTimer != null) return;

    _healthCheckTimer = Timer.periodic(
      widget.refreshInterval,
      (_) {
        if (mounted) {
          _checkHealth();
        }
      },
    );
  }

  void _stopAutoRefresh() {
    _healthCheckTimer?.cancel();
    _healthCheckTimer = null;
  }

  void _toggleAutoRefresh() {
    setState(() {
      _autoRefresh = !_autoRefresh;
      if (_autoRefresh) {
        _startAutoRefresh();
      } else {
        _stopAutoRefresh();
      }
    });
  }

  Future<void> _checkHealth() async {
    if (_isLoading) return;

    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final apiService = ref.read(apiServiceProvider);
      final response = await apiService.getSystemHealth();
      
      if (mounted) {
        setState(() {
          _healthData = response;
          _lastCheck = DateTime.now();
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _error = e.toString();
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    Icon(
                      Icons.monitor_heart,
                      color: Theme.of(context).primaryColor,
                      size: 28,
                    ),
                    const SizedBox(width: 12),
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'System Health Monitor',
                          style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: isDark ? Colors.white : Colors.black87,
                          ),
                        ),
                        if (_lastCheck != null)
                          Text(
                            'Last check: ${_formatTime(_lastCheck!)}',
                            style: TextStyle(
                              fontSize: 12,
                              color: isDark ? Colors.grey[400] : Colors.grey[600],
                            ),
                          ),
                      ],
                    ),
                  ],
                ),
                Row(
                  children: [
                    // Auto-refresh toggle
                    Tooltip(
                      message: _autoRefresh
                          ? 'Tắt tự động làm mới (${widget.refreshInterval.inSeconds}s)'
                          : 'Bật tự động làm mới (${widget.refreshInterval.inSeconds}s)',
                      child: InkWell(
                        onTap: _toggleAutoRefresh,
                        borderRadius: BorderRadius.circular(8),
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 12,
                            vertical: 8,
                          ),
                          decoration: BoxDecoration(
                            color: _autoRefresh
                                ? Theme.of(context).primaryColor.withOpacity(0.1)
                                : Colors.transparent,
                            border: Border.all(
                              color: _autoRefresh
                                  ? Theme.of(context).primaryColor
                                  : (isDark ? Colors.grey[700]! : Colors.grey[300]!),
                            ),
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Row(
                            children: [
                              Icon(
                                _autoRefresh ? Icons.pause : Icons.play_arrow,
                                size: 18,
                                color: _autoRefresh
                                    ? Theme.of(context).primaryColor
                                    : (isDark ? Colors.grey[400] : Colors.grey[600]),
                              ),
                              const SizedBox(width: 4),
                              Text(
                                _autoRefresh ? 'Auto' : 'Manual',
                                style: TextStyle(
                                  fontSize: 12,
                                  fontWeight: FontWeight.w600,
                                  color: _autoRefresh
                                      ? Theme.of(context).primaryColor
                                      : (isDark ? Colors.grey[400] : Colors.grey[600]),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    // Manual refresh button
                    IconButton(
                      onPressed: _isLoading ? null : _checkHealth,
                      icon: _isLoading
                          ? SizedBox(
                              width: 20,
                              height: 20,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                valueColor: AlwaysStoppedAnimation<Color>(
                                  Theme.of(context).primaryColor,
                                ),
                              ),
                            )
                          : const Icon(Icons.refresh),
                      tooltip: 'Làm mới ngay',
                    ),
                  ],
                ),
              ],
            ),
            const SizedBox(height: 24),

            // Error state
            if (_error != null)
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.red.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.red.withOpacity(0.3)),
                ),
                child: Row(
                  children: [
                    Icon(Icons.error_outline, color: Colors.red[700]),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Lỗi khi kiểm tra health',
                            style: TextStyle(
                              fontWeight: FontWeight.bold,
                              color: Colors.red[700],
                            ),
                          ),
                          Text(
                            _error!,
                            style: TextStyle(
                              fontSize: 12,
                              color: Colors.red[600],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),

            // Health components
            if (_healthData != null) ...[
              _buildHealthComponent(
                'Ollama (Local LLM)',
                _healthData!['ollama_status'] ?? 'unknown',
                _healthData!['ollama_message'],
                Icons.computer,
                isDark,
              ),
              const SizedBox(height: 12),
              _buildHealthComponent(
                'Groq API (Cloud LLM)',
                _healthData!['groq_status'] ?? 'unknown',
                _healthData!['groq_message'],
                Icons.cloud,
                isDark,
              ),
              const SizedBox(height: 12),
              _buildHealthComponent(
                'FAISS VectorStore',
                _healthData!['faiss_status'] ?? 'unknown',
                _healthData!['faiss_message'],
                Icons.storage,
                isDark,
              ),
              const SizedBox(height: 12),
              _buildHealthComponent(
                'BM25 Index',
                _healthData!['bm25_status'] ?? 'unknown',
                _healthData!['bm25_message'],
                Icons.search,
                isDark,
              ),
              const SizedBox(height: 12),
              _buildHealthComponent(
                'PostgreSQL Database',
                _healthData!['database_status'] ?? 'unknown',
                null,
                Icons.storage,
                isDark,
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildHealthComponent(
    String name,
    String status,
    String? message,
    IconData icon,
    bool isDark,
  ) {
    Color statusColor;
    IconData statusIcon;

    switch (status.toLowerCase()) {
      case 'healthy':
      case 'ready':
        statusColor = Colors.green;
        statusIcon = Icons.check_circle;
        break;
      case 'warning':
        statusColor = Colors.orange;
        statusIcon = Icons.warning;
        break;
      case 'error':
      case 'not_configured':
        statusColor = Colors.red;
        statusIcon = Icons.error;
        break;
      default:
        statusColor = Colors.grey;
        statusIcon = Icons.help;
    }

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: isDark ? Colors.grey[850] : Colors.grey[50],
        borderRadius: BorderRadius.circular(8),
        border: Border.all(
          color: statusColor.withOpacity(0.3),
          width: 2,
        ),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: statusColor.withOpacity(0.1),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Icon(icon, color: statusColor, size: 24),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: TextStyle(
                    fontWeight: FontWeight.w600,
                    fontSize: 14,
                    color: isDark ? Colors.white : Colors.black87,
                  ),
                ),
                if (message != null) ...[
                  const SizedBox(height: 4),
                  Text(
                    message,
                    style: TextStyle(
                      fontSize: 12,
                      color: isDark ? Colors.grey[400] : Colors.grey[600],
                    ),
                  ),
                ],
              ],
            ),
          ),
          Icon(
            statusIcon,
            color: statusColor,
            size: 28,
          ),
        ],
      ),
    );
  }

  String _formatTime(DateTime time) {
    final now = DateTime.now();
    final diff = now.difference(time);

    if (diff.inSeconds < 60) {
      return '${diff.inSeconds}s ago';
    } else if (diff.inMinutes < 60) {
      return '${diff.inMinutes}m ago';
    } else {
      return '${diff.inHours}h ago';
    }
  }
}
