import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../models/rule_model.dart';
import '../../providers/rules_provider.dart';

class ParametersDialog extends ConsumerStatefulWidget {
  const ParametersDialog({super.key});

  @override
  ConsumerState<ParametersDialog> createState() => _ParametersDialogState();
}

class _ParametersDialogState extends ConsumerState<ParametersDialog> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      ref.read(rulesProvider).loadParameters();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Dialog(
      child: Container(
        width: 800,
        constraints: const BoxConstraints(maxHeight: 600),
        child: Column(
          children: [
            // Header
            Container(
              padding: const EdgeInsets.all(24),
              decoration: BoxDecoration(
                color: Colors.orange.withOpacity(0.1),
                border: Border(bottom: BorderSide(color: Colors.grey.shade300)),
              ),
              child: Row(
                children: [
                  const Icon(Icons.settings, color: Colors.orange),
                  const SizedBox(width: 12),
                  Text(
                    'Quản lý tham số',
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  const Spacer(),
                  IconButton(
                    onPressed: () => Navigator.pop(context),
                    icon: const Icon(Icons.close),
                  ),
                ],
              ),
            ),
            // Parameters list
            Expanded(
              child: Consumer(
                builder: (context, ref, child) {
                  final provider = ref.watch(rulesProvider);
                  
                  if (provider.isLoading) {
                    return const Center(child: CircularProgressIndicator());
                  }

                  final parameters = provider.parameters;

                  if (parameters.isEmpty) {
                    return const Center(
                      child: Text('Không có tham số nào'),
                    );
                  }

                  return ListView.separated(
                    padding: const EdgeInsets.all(24),
                    itemCount: parameters.length,
                    separatorBuilder: (context, index) => const Divider(),
                    itemBuilder: (context, index) {
                      final param = parameters[index];
                      return _buildParameterCard(context, provider, param);
                    },
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildParameterCard(
    BuildContext context,
    RulesNotifier provider,
    RuleParameter param,
  ) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        param.paramName,
                        style: const TextStyle(
                          fontWeight: FontWeight.bold,
                          fontSize: 16,
                        ),
                      ),
                      if (param.description != null) ...[
                        const SizedBox(height: 4),
                        Text(
                          param.description!,
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                      ],
                    ],
                  ),
                ),
                IconButton(
                  icon: const Icon(Icons.edit, size: 20),
                  onPressed: () => _showEditDialog(context, provider, param),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.grey.shade100,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Loại: ${param.paramType}',
                    style: const TextStyle(
                      fontFamily: 'monospace',
                      fontSize: 12,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Giá trị:',
                    style: TextStyle(
                      fontSize: 12,
                      color: Colors.grey.shade700,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    _formatValue(param.paramValue),
                    style: const TextStyle(
                      fontFamily: 'monospace',
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  String _formatValue(dynamic value) {
    if (value is Map) {
      const encoder = JsonEncoder.withIndent('  ');
      return encoder.convert(value);
    }
    return value.toString();
  }

  void _showEditDialog(
    BuildContext context,
    RulesNotifier provider,
    RuleParameter param,
  ) {
    final valueController = TextEditingController(
      text: _formatValue(param.paramValue),
    );
    final descController = TextEditingController(text: param.description ?? '');

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Sửa tham số: ${param.paramName}'),
        content: SizedBox(
          width: 500,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: descController,
                decoration: const InputDecoration(
                  labelText: 'Mô tả',
                  border: OutlineInputBorder(),
                ),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: valueController,
                decoration: const InputDecoration(
                  labelText: 'Giá trị (JSON)',
                  border: OutlineInputBorder(),
                ),
                maxLines: 5,
                style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Hủy'),
          ),
          ElevatedButton(
            onPressed: () async {
              try {
                final value = jsonDecode(valueController.text);
                final updatedParam = RuleParameter(
                  paramId: param.paramId,
                  paramName: param.paramName,
                  paramType: param.paramType,
                  paramValue: value,
                  description: descController.text.trim().isEmpty
                      ? null
                      : descController.text.trim(),
                );

                final success = await provider.updateParameter(
                  param.paramName,
                  updatedParam,
                );

                if (success && context.mounted) {
                  Navigator.pop(context);
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Đã cập nhật tham số')),
                  );
                }
              } catch (e) {
                if (context.mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text('Lỗi: $e'),
                      backgroundColor: Colors.red,
                    ),
                  );
                }
              }
            },
            child: const Text('Lưu'),
          ),
        ],
      ),
    );
  }
}
