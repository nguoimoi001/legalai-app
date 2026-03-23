import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../models/rule_model.dart';
import '../../providers/rules_provider.dart';

class RuleFormDialog extends ConsumerStatefulWidget {
  final Rule? rule;

  const RuleFormDialog({super.key, this.rule});

  @override
  ConsumerState<RuleFormDialog> createState() => _RuleFormDialogState();
}

class _RuleFormDialogState extends ConsumerState<RuleFormDialog> {
  final _formKey = GlobalKey<FormState>();
  late TextEditingController _ruleIdController;
  late TextEditingController _ruleNameController;
  late TextEditingController _messageController;
  late TextEditingController _legalRefController;
  late TextEditingController _recommendationController;
  late TextEditingController _descriptionController;
  late TextEditingController _configController;
  
  String _ruleType = 'validation';
  String _category = 'working_hours';
  String _severity = 'medium';
  String _issueCategory = 'legal_violation';
  String _conditionType = 'regex';
  bool _isActive = true;
  int _executionOrder = 100;
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    final rule = widget.rule;
    
    _ruleIdController = TextEditingController(text: rule?.ruleId ?? '');
    _ruleNameController = TextEditingController(text: rule?.ruleName ?? '');
    _messageController = TextEditingController(text: rule?.messageTemplate ?? '');
    _legalRefController = TextEditingController(text: rule?.legalReference ?? '');
    _recommendationController = TextEditingController(text: rule?.recommendationTemplate ?? '');
    _descriptionController = TextEditingController(text: rule?.description ?? '');
    _configController = TextEditingController(
      text: rule != null ? _formatJson(rule.conditionConfig) : '{}',
    );
    
    if (rule != null) {
      _ruleType = rule.ruleType;
      _category = rule.category;
      _severity = rule.severity;
      _issueCategory = rule.issueCategory;
      _conditionType = rule.conditionType;
      _isActive = rule.isActive;
      _executionOrder = rule.executionOrder;
    }
  }

  String _formatJson(Map<String, dynamic> json) {
    try {
      const encoder = JsonEncoder.withIndent('  ');
      return encoder.convert(json);
    } catch (e) {
      return json.toString();
    }
  }

  @override
  void dispose() {
    _ruleIdController.dispose();
    _ruleNameController.dispose();
    _messageController.dispose();
    _legalRefController.dispose();
    _recommendationController.dispose();
    _descriptionController.dispose();
    _configController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isEdit = widget.rule != null;

    return Dialog(
      child: Container(
        width: 900,
        constraints: const BoxConstraints(maxHeight: 800),
        child: Column(
          children: [
            // Header
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
              decoration: BoxDecoration(
                color: Theme.of(context).primaryColor.withOpacity(0.1),
                border: Border(
                  bottom: BorderSide(color: Colors.grey.shade300),
                ),
              ),
              child: Row(
                children: [
                  Icon(
                    isEdit ? Icons.edit : Icons.add,
                    color: Theme.of(context).primaryColor,
                    size: 24,
                  ),
                  const SizedBox(width: 12),
                  Text(
                    isEdit ? 'Sửa quy tắc' : 'Thêm quy tắc mới',
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  const Spacer(),
                  IconButton(
                    onPressed: () => Navigator.pop(context),
                    icon: const Icon(Icons.close),
                    padding: const EdgeInsets.all(8),
                  ),
                ],
              ),
            ),
            // Form
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(24),
                child: Form(
                  key: _formKey,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      // SECTION 1: Thông tin cơ bản
                      _buildSectionTitle('Thông tin cơ bản'),
                      const SizedBox(height: 16),
                      
                      // Rule ID
                      _buildFieldLabel('ID quy tắc', required: true),
                      const SizedBox(height: 8),
                      TextFormField(
                        controller: _ruleIdController,
                        decoration: InputDecoration(
                          hintText: 'VD: CUSTOM001',
                          border: const OutlineInputBorder(),
                          contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 14),
                          filled: !isEdit ? false : true,
                          fillColor: !isEdit ? null : Colors.grey.shade100,
                        ),
                        enabled: !isEdit,
                        validator: (value) {
                          if (value == null || value.isEmpty) {
                            return 'Vui lòng nhập ID';
                          }
                          if (!RegExp(r'^[A-Z0-9_]+$').hasMatch(value)) {
                            return 'ID chỉ chứa chữ in hoa, số và _';
                          }
                          return null;
                        },
                      ),
                      const SizedBox(height: 20),
                      
                      // Rule Name
                      _buildFieldLabel('Tên quy tắc', required: true),
                      const SizedBox(height: 8),
                      TextFormField(
                        controller: _ruleNameController,
                        decoration: const InputDecoration(
                          hintText: 'Nhập tên quy tắc',
                          border: OutlineInputBorder(),
                          contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 14),
                        ),
                        validator: (value) {
                          if (value == null || value.isEmpty) {
                            return 'Vui lòng nhập tên';
                          }
                          return null;
                        },
                      ),
                      
                      const SizedBox(height: 32),
                      
                      // SECTION 2: Phân loại quy tắc
                      _buildSectionTitle('Phân loại quy tắc'),
                      const SizedBox(height: 16),
                      
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                _buildFieldLabel('Loại quy tắc'),
                                const SizedBox(height: 8),
                                DropdownButtonFormField<String>(
                                  value: _ruleType,
                                  decoration: const InputDecoration(
                                    border: OutlineInputBorder(),
                                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                                    isDense: true,
                                  ),
                                  items: const [
                                    DropdownMenuItem(value: 'mandatory', child: Text('Bắt buộc')),
                                    DropdownMenuItem(value: 'validation', child: Text('Kiểm tra')),
                                    DropdownMenuItem(value: 'calculation', child: Text('Tính toán')),
                                    DropdownMenuItem(value: 'logic', child: Text('Logic')),
                                    DropdownMenuItem(value: 'industry', child: Text('Ngành')),
                                  ],
                                  onChanged: (value) => setState(() => _ruleType = value!),
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(width: 16),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                _buildFieldLabel('Danh mục'),
                                const SizedBox(height: 8),
                                DropdownButtonFormField<String>(
                                  value: _category,
                                  decoration: const InputDecoration(
                                    border: OutlineInputBorder(),
                                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                                    isDense: true,
                                  ),
                                  items: const [
                                    DropdownMenuItem(value: 'working_hours', child: Text('Giờ làm việc')),
                                    DropdownMenuItem(value: 'salary', child: Text('Lương')),
                                    DropdownMenuItem(value: 'mandatory', child: Text('Bắt buộc')),
                                    DropdownMenuItem(value: 'fairness', child: Text('Công bằng')),
                                    DropdownMenuItem(value: 'custom', child: Text('Tùy chỉnh')),
                                  ],
                                  onChanged: (value) => setState(() => _category = value!),
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(width: 16),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                _buildFieldLabel('Mức độ nghiêm trọng'),
                                const SizedBox(height: 8),
                                DropdownButtonFormField<String>(
                                  value: _severity,
                                  decoration: const InputDecoration(
                                    border: OutlineInputBorder(),
                                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                                    isDense: true,
                                  ),
                                  items: const [
                                    DropdownMenuItem(value: 'critical', child: Text('Nghiêm trọng')),
                                    DropdownMenuItem(value: 'high', child: Text('Cao')),
                                    DropdownMenuItem(value: 'medium', child: Text('Trung bình')),
                                    DropdownMenuItem(value: 'low', child: Text('Thấp')),
                                    DropdownMenuItem(value: 'info', child: Text('Thông tin')),
                                  ],
                                  onChanged: (value) => setState(() => _severity = value!),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                      
                      const SizedBox(height: 32),
                      
                      // SECTION 3: Cấu hình điều kiện
                      _buildSectionTitle('Cấu hình điều kiện'),
                      const SizedBox(height: 16),
                      
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                _buildFieldLabel('Loại vấn đề'),
                                const SizedBox(height: 8),
                                DropdownButtonFormField<String>(
                                  value: _issueCategory,
                                  decoration: const InputDecoration(
                                    border: OutlineInputBorder(),
                                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                                    isDense: true,
                                  ),
                                  items: const [
                                    DropdownMenuItem(value: 'legal_violation', child: Text('Vi phạm pháp luật')),
                                    DropdownMenuItem(value: 'missing_info', child: Text('Thiếu thông tin')),
                                    DropdownMenuItem(value: 'unclear', child: Text('Không rõ ràng')),
                                    DropdownMenuItem(value: 'calculation_error', child: Text('Lỗi tính toán')),
                                    DropdownMenuItem(value: 'logic_error', child: Text('Lỗi logic')),
                                    DropdownMenuItem(value: 'suggestion', child: Text('Gợi ý')),
                                  ],
                                  onChanged: (value) => setState(() => _issueCategory = value!),
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(width: 16),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                _buildFieldLabel('Loại điều kiện kiểm tra'),
                                const SizedBox(height: 8),
                                DropdownButtonFormField<String>(
                                  value: _conditionType,
                                  decoration: const InputDecoration(
                                    border: OutlineInputBorder(),
                                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                                    isDense: true,
                                  ),
                                  items: const [
                                    DropdownMenuItem(value: 'regex', child: Text('Regex')),
                                    DropdownMenuItem(value: 'numeric_compare', child: Text('So sánh số')),
                                    DropdownMenuItem(value: 'keyword_check', child: Text('Kiểm tra từ khóa')),
                                    DropdownMenuItem(value: 'length_check', child: Text('Kiểm tra độ dài')),
                                    DropdownMenuItem(value: 'custom_function', child: Text('Hàm tùy chỉnh')),
                                  ],
                                  onChanged: (value) => setState(() => _conditionType = value!),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                      
                      const SizedBox(height: 20),
                      
                      // Condition Config JSON
                      _buildFieldLabel('Cấu hình điều kiện (JSON)', required: true),
                      const SizedBox(height: 4),
                      const Text(
                        'Nhập cấu hình dạng JSON cho điều kiện kiểm tra',
                        style: TextStyle(fontSize: 12, color: Colors.grey, fontStyle: FontStyle.italic),
                      ),
                      const SizedBox(height: 8),
                      TextFormField(
                        controller: _configController,
                        decoration: const InputDecoration(
                          border: OutlineInputBorder(),
                          contentPadding: EdgeInsets.all(12),
                          hintText: '{\n  "pattern": "...",\n  "threshold": 100\n}',
                        ),
                        maxLines: 6,
                        style: const TextStyle(fontFamily: 'monospace', fontSize: 13),
                        validator: (value) {
                          if (value == null || value.isEmpty) {
                            return 'Vui lòng nhập cấu hình';
                          }
                          try {
                            jsonDecode(value);
                          } catch (e) {
                            return 'JSON không hợp lệ';
                          }
                          return null;
                        },
                      ),
                      
                      const SizedBox(height: 32),
                      
                      // SECTION 4: Thông báo và khuyến nghị
                      _buildSectionTitle('Thông báo và khuyến nghị'),
                      const SizedBox(height: 16),
                      
                      // Message Template
                      _buildFieldLabel('Mẫu thông báo', required: true),
                      const SizedBox(height: 8),
                      TextFormField(
                        controller: _messageController,
                        decoration: const InputDecoration(
                          hintText: 'VD: Lương {extracted_value}đ thấp hơn mức tối thiểu',
                          border: OutlineInputBorder(),
                          contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 14),
                        ),
                        maxLines: 2,
                        validator: (value) {
                          if (value == null || value.isEmpty) {
                            return 'Vui lòng nhập mẫu thông báo';
                          }
                          return null;
                        },
                      ),
                      const SizedBox(height: 20),
                      
                      // Legal Reference
                      _buildFieldLabel('Tham chiếu pháp lý'),
                      const SizedBox(height: 8),
                      TextFormField(
                        controller: _legalRefController,
                        decoration: const InputDecoration(
                          hintText: 'VD: Nghị định 38/2022/NĐ-CP - Điều 3',
                          border: OutlineInputBorder(),
                          contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 14),
                        ),
                      ),
                      const SizedBox(height: 20),
                      
                      // Recommendation Template
                      _buildFieldLabel('Mẫu khuyến nghị'),
                      const SizedBox(height: 8),
                      TextFormField(
                        controller: _recommendationController,
                        decoration: const InputDecoration(
                          hintText: 'VD: Điều chỉnh lương lên tối thiểu {threshold_value}đ',
                          border: OutlineInputBorder(),
                          contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 14),
                        ),
                        maxLines: 2,
                      ),
                      
                      const SizedBox(height: 32),
                      
                      // SECTION 5: Thông tin bổ sung
                      _buildSectionTitle('Thông tin bổ sung'),
                      const SizedBox(height: 16),
                      
                      // Description
                      _buildFieldLabel('Mô tả quy tắc'),
                      const SizedBox(height: 8),
                      TextFormField(
                        controller: _descriptionController,
                        decoration: const InputDecoration(
                          hintText: 'Mô tả chi tiết về quy tắc này',
                          border: OutlineInputBorder(),
                          contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 14),
                        ),
                        maxLines: 3,
                      ),
                      const SizedBox(height: 20),
                      
                      // Execution Order & Active Status
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Expanded(
                            flex: 2,
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                _buildFieldLabel('Thứ tự thực thi'),
                                const SizedBox(height: 8),
                                TextFormField(
                                  initialValue: _executionOrder.toString(),
                                  decoration: const InputDecoration(
                                    hintText: '100',
                                    border: OutlineInputBorder(),
                                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 14),
                                  ),
                                  keyboardType: TextInputType.number,
                                  onChanged: (value) {
                                    _executionOrder = int.tryParse(value) ?? 100;
                                  },
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(width: 16),
                          Expanded(
                            flex: 3,
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                _buildFieldLabel('Trạng thái'),
                                const SizedBox(height: 8),
                                Container(
                                  decoration: BoxDecoration(
                                    border: Border.all(color: Colors.grey.shade300),
                                    borderRadius: BorderRadius.circular(4),
                                  ),
                                  child: CheckboxListTile(
                                    title: const Text('Kích hoạt quy tắc'),
                                    subtitle: const Text(
                                      'Quy tắc sẽ được áp dụng ngay',
                                      style: TextStyle(fontSize: 11),
                                    ),
                                    value: _isActive,
                                    onChanged: (value) => setState(() => _isActive = value!),
                                    controlAffinity: ListTileControlAffinity.leading,
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            ),
            // Actions
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
              decoration: BoxDecoration(
                color: Colors.grey.shade50,
                border: Border(
                  top: BorderSide(color: Colors.grey.shade300),
                ),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.end,
                children: [
                  OutlinedButton(
                    onPressed: _isLoading ? null : () => Navigator.pop(context),
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
                    ),
                    child: const Text('Hủy'),
                  ),
                  const SizedBox(width: 12),
                  ElevatedButton(
                    onPressed: _isLoading ? null : _saveRule,
                    style: ElevatedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
                    ),
                    child: _isLoading
                        ? const SizedBox(
                            width: 20,
                            height: 20,
                            child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                          )
                        : Text(isEdit ? 'Cập nhật' : 'Tạo mới'),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildSectionTitle(String title) {
    return Row(
      children: [
        Container(
          width: 4,
          height: 20,
          decoration: BoxDecoration(
            color: Theme.of(context).primaryColor,
            borderRadius: BorderRadius.circular(2),
          ),
        ),
        const SizedBox(width: 12),
        Text(
          title,
          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w600,
                color: Theme.of(context).primaryColor,
              ),
        ),
      ],
    );
  }

  Widget _buildFieldLabel(String label, {bool required = false}) {
    return RichText(
      text: TextSpan(
        text: label,
        style: const TextStyle(
          fontSize: 14,
          fontWeight: FontWeight.w500,
          color: Colors.black87,
        ),
        children: required
            ? [
                const TextSpan(
                  text: ' *',
                  style: TextStyle(color: Colors.red),
                ),
              ]
            : [],
      ),
    );
  }

  Future<void> _saveRule() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _isLoading = true);

    try {
      final conditionConfig = jsonDecode(_configController.text) as Map<String, dynamic>;
      
      final rule = Rule(
        ruleId: _ruleIdController.text.trim(),
        ruleName: _ruleNameController.text.trim(),
        ruleType: _ruleType,
        category: _category,
        severity: _severity,
        issueCategory: _issueCategory,
        conditionType: _conditionType,
        conditionConfig: conditionConfig,
        messageTemplate: _messageController.text.trim(),
        legalReference: _legalRefController.text.trim().isEmpty 
            ? null 
            : _legalRefController.text.trim(),
        recommendationTemplate: _recommendationController.text.trim().isEmpty 
            ? null 
            : _recommendationController.text.trim(),
        isActive: _isActive,
        isSystemRule: false,
        executionOrder: _executionOrder,
        description: _descriptionController.text.trim().isEmpty 
            ? null 
            : _descriptionController.text.trim(),
      );

      final provider = ref.read(rulesProvider);
      final success = widget.rule == null
          ? await provider.createRule(rule)
          : await provider.updateRule(widget.rule!.ruleId, rule);

      if (success && mounted) {
        Navigator.pop(context, true);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(widget.rule == null ? 'Đã tạo quy tắc' : 'Đã cập nhật quy tắc'),
          ),
        );
      } else if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Lỗi: ${provider.error}'),
            backgroundColor: Colors.red,
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Lỗi: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }
}
