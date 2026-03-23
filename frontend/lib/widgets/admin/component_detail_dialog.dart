import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

class ComponentDetailDialog extends StatelessWidget {
  final String componentName;
  final String status;
  final String? message;
  final Map<String, dynamic>? details;

  const ComponentDetailDialog({
    super.key,
    required this.componentName,
    required this.status,
    this.message,
    this.details,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Dialog(
      child: Container(
        width: 600,
        constraints: const BoxConstraints(maxHeight: 700),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // Header
            Container(
              padding: const EdgeInsets.all(24),
              decoration: BoxDecoration(
                color: isDark ? Colors.grey[850] : Colors.grey[100],
                borderRadius: const BorderRadius.only(
                  topLeft: Radius.circular(4),
                  topRight: Radius.circular(4),
                ),
              ),
              child: Row(
                children: [
                  Icon(
                    _getStatusIcon(status),
                    color: _getStatusColor(status),
                    size: 32,
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          componentName,
                          style: TextStyle(
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                            color: isDark ? Colors.white : Colors.black87,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 4,
                          ),
                          decoration: BoxDecoration(
                            color: _getStatusColor(status).withOpacity(0.1),
                            borderRadius: BorderRadius.circular(4),
                          ),
                          child: Text(
                            status.toUpperCase(),
                            style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.bold,
                              color: _getStatusColor(status),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    onPressed: () => Navigator.of(context).pop(),
                    icon: const Icon(Icons.close),
                  ),
                ],
              ),
            ),

            // Content
            Flexible(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(24),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // Message
                    if (message != null) ...[
                      _buildSection(
                        'Status Message',
                        message!,
                        isDark,
                      ),
                      const SizedBox(height: 24),
                    ],

                    // Suggested Fix
                    if (status.toLowerCase() == 'error' ||
                        status.toLowerCase() == 'not_configured') ...[
                      _buildSection(
                        'Suggested Fix',
                        _getSuggestedFix(componentName),
                        isDark,
                        isWarning: true,
                      ),
                      const SizedBox(height: 24),
                    ],

                    // Details
                    if (details != null && details!.isNotEmpty) ...[
                      Text(
                        'Technical Details',
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                          color: isDark ? Colors.white : Colors.black87,
                        ),
                      ),
                      const SizedBox(height: 12),
                      Container(
                        padding: const EdgeInsets.all(16),
                        decoration: BoxDecoration(
                          color: isDark ? Colors.grey[900] : Colors.grey[100],
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(
                            color: isDark ? Colors.grey[800]! : Colors.grey[300]!,
                          ),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: details!.entries.map((entry) {
                            return Padding(
                              padding: const EdgeInsets.only(bottom: 8),
                              child: Row(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  SizedBox(
                                    width: 150,
                                    child: Text(
                                      '${entry.key}:',
                                      style: TextStyle(
                                        fontWeight: FontWeight.w600,
                                        color: isDark
                                            ? Colors.grey[400]
                                            : Colors.grey[700],
                                      ),
                                    ),
                                  ),
                                  Expanded(
                                    child: SelectableText(
                                      entry.value.toString(),
                                      style: TextStyle(
                                        fontFamily: 'monospace',
                                        color: isDark
                                            ? Colors.grey[300]
                                            : Colors.grey[800],
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                            );
                          }).toList(),
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            ),

            // Actions
            Container(
              padding: const EdgeInsets.all(24),
              decoration: BoxDecoration(
                color: isDark ? Colors.grey[850] : Colors.grey[100],
                borderRadius: const BorderRadius.only(
                  bottomLeft: Radius.circular(4),
                  bottomRight: Radius.circular(4),
                ),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.end,
                children: [
                  if (details != null)
                    TextButton.icon(
                      onPressed: () {
                        Clipboard.setData(
                          ClipboardData(text: details.toString()),
                        );
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(
                            content: Text('Copied to clipboard'),
                            duration: Duration(seconds: 2),
                          ),
                        );
                      },
                      icon: const Icon(Icons.copy, size: 18),
                      label: const Text('Copy Details'),
                    ),
                  const SizedBox(width: 8),
                  ElevatedButton(
                    onPressed: () => Navigator.of(context).pop(),
                    child: const Text('Close'),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSection(String title, String content, bool isDark,
      {bool isWarning = false}) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title,
          style: TextStyle(
            fontSize: 16,
            fontWeight: FontWeight.bold,
            color: isDark ? Colors.white : Colors.black87,
          ),
        ),
        const SizedBox(height: 8),
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: isWarning
                ? Colors.orange.withOpacity(0.1)
                : (isDark ? Colors.grey[850] : Colors.grey[50]),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(
              color: isWarning
                  ? Colors.orange.withOpacity(0.3)
                  : (isDark ? Colors.grey[700]! : Colors.grey[300]!),
            ),
          ),
          child: Text(
            content,
            style: TextStyle(
              fontSize: 14,
              color: isDark ? Colors.grey[300] : Colors.grey[800],
            ),
          ),
        ),
      ],
    );
  }

  Color _getStatusColor(String status) {
    switch (status.toLowerCase()) {
      case 'healthy':
      case 'ready':
        return Colors.green;
      case 'warning':
        return Colors.orange;
      case 'error':
      case 'not_configured':
        return Colors.red;
      default:
        return Colors.grey;
    }
  }

  IconData _getStatusIcon(String status) {
    switch (status.toLowerCase()) {
      case 'healthy':
      case 'ready':
        return Icons.check_circle;
      case 'warning':
        return Icons.warning;
      case 'error':
      case 'not_configured':
        return Icons.error;
      default:
        return Icons.help;
    }
  }

  String _getSuggestedFix(String componentName) {
    if (componentName.contains('Ollama')) {
      return '''
1. Make sure Ollama is installed: https://ollama.ai
2. Start Ollama server: ollama serve
3. Pull required model: ollama pull llama3.2:3b
4. Check if server is running on http://localhost:11434
''';
    } else if (componentName.contains('Groq')) {
      return '''
1. Get API key from: https://console.groq.com
2. Add to .env file: GROQ_API_KEY=your_key_here
3. Restart backend server
4. Verify key is configured in System Config
''';
    } else if (componentName.contains('FAISS')) {
      return '''
1. Go to Legal Docs Management
2. Upload legal documents (PDF/DOCX/TXT)
3. Click "Re-index VectorStore"
4. Wait for indexing to complete
''';
    } else if (componentName.contains('BM25')) {
      return '''
1. BM25 index is created automatically with FAISS
2. Re-index VectorStore from Legal Docs Management
3. Check if Data/luat_vectorstore/bm25_data.pkl exists
''';
    } else if (componentName.contains('Database')) {
      return '''
1. Check PostgreSQL is running
2. Verify connection string in .env
3. Run database migrations: python setup_database.py
4. Check database logs for errors
''';
    }
    return 'Please check the component configuration and logs.';
  }
}
