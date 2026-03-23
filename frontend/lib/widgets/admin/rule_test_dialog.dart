import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../models/rule_model.dart';
import '../../providers/rules_provider.dart';
import '../../core/theme/app_theme.dart';

class RuleTestDialog extends ConsumerStatefulWidget {
  final Rule rule;

  const RuleTestDialog({super.key, required this.rule});

  @override
  ConsumerState<RuleTestDialog> createState() => _RuleTestDialogState();
}

class _RuleTestDialogState extends ConsumerState<RuleTestDialog> {
  final _textController = TextEditingController();
  final _regionController = TextEditingController(text: 'IV');
  List<RuleTestResult>? _results;
  bool _isLoading = false;

  @override
  void dispose() {
    _textController.dispose();
    _regionController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Dialog(
      child: Container(
        width: 700,
        constraints: const BoxConstraints(maxHeight: 600),
        child: Column(
          children: [
            // Header
            Container(
              padding: const EdgeInsets.all(24),
              decoration: BoxDecoration(
                color: Colors.blue.withOpacity(0.1),
                border: Border(bottom: BorderSide(color: Colors.grey.shade300)),
              ),
              child: Row(
                children: [
                  const Icon(Icons.science, color: Colors.blue),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Test quy tắc',
                          style: Theme.of(context).textTheme.titleLarge,
                        ),
                        Text(
                          widget.rule.ruleName,
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    onPressed: () => Navigator.pop(context),
                    icon: const Icon(Icons.close),
                  ),
                ],
              ),
            ),
            // Form
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(24),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // Test text
                    TextField(
                      controller: _textController,
                      decoration: const InputDecoration(
                        labelText: 'Văn bản test',
                        hintText: 'Nhập văn bản để test quy tắc...',
                        border: OutlineInputBorder(),
                      ),
                      maxLines: 5,
                    ),
                    const SizedBox(height: 16),
                    // Context (for rules that need it)
                    if (widget.rule.conditionConfig['context_dependent'] == true)
                      TextField(
                        controller: _regionController,
                        decoration: const InputDecoration(
                          labelText: 'Vùng (context)',
                          hintText: 'I, II, III, IV',
                          border: OutlineInputBorder(),
                        ),
                      ),
                    const SizedBox(height: 24),
                    // Test button
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton.icon(
                        onPressed: _isLoading ? null : _testRule,
                        icon: _isLoading
                            ? const SizedBox(
                                width: 16,
                                height: 16,
                                child: CircularProgressIndicator(strokeWidth: 2),
                              )
                            : const Icon(Icons.play_arrow),
                        label: const Text('Chạy test'),
                      ),
                    ),
                    const SizedBox(height: 24),
                    // Results
                    if (_results != null) ...[
                      const Divider(),
                      const SizedBox(height: 16),
                      Text(
                        'Kết quả',
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                      const SizedBox(height: 16),
                      if (_results!.isEmpty)
                        Container(
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            color: Colors.green.withOpacity(0.1),
                            borderRadius: BorderRadius.circular(8),
                            border: Border.all(color: Colors.green),
                          ),
                          child: const Row(
                            children: [
                              Icon(Icons.check_circle, color: Colors.green),
                              SizedBox(width: 12),
                              Expanded(
                                child: Text('✅ Không phát hiện vi phạm'),
                              ),
                            ],
                          ),
                        )
                      else
                        ..._results!.map((result) => _buildResultCard(result)),
                    ],
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildResultCard(RuleTestResult result) {
    Color color;
    switch (result.severity) {
      case 'critical':
        color = AppTheme.riskHigh;
        break;
      case 'high':
        color = Colors.orange;
        break;
      case 'medium':
        color = AppTheme.riskMedium;
        break;
      default:
        color = AppTheme.riskLow;
    }

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.warning, color: color, size: 20),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  result.message,
                  style: TextStyle(
                    color: color,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
            ],
          ),
          if (result.legalReference != null) ...[
            const SizedBox(height: 8),
            Text(
              '📖 ${result.legalReference}',
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
          if (result.recommendation != null) ...[
            const SizedBox(height: 8),
            Text(
              '💡 ${result.recommendation}',
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
        ],
      ),
    );
  }

  Future<void> _testRule() async {
    if (_textController.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Vui lòng nhập văn bản test')),
      );
      return;
    }

    setState(() => _isLoading = true);

    try {
      final provider = ref.read(rulesProvider);
      final testContext = widget.rule.conditionConfig['context_dependent'] == true
          ? {'region': _regionController.text.trim()}
          : null;

      final results = await provider.testRule(
        widget.rule.ruleId,
        _textController.text.trim(),
        testContext,
      );

      setState(() {
        _results = results;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Lỗi: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }
}
