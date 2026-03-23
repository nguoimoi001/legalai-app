import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/rules_provider.dart';
import '../../models/rule_model.dart';
import '../../widgets/admin/rule_form_dialog.dart';
import '../../widgets/admin/rule_test_dialog.dart';
import '../../widgets/admin/parameters_dialog.dart';

class RulesManagementScreen extends ConsumerStatefulWidget {
  const RulesManagementScreen({super.key});

  @override
  ConsumerState<RulesManagementScreen> createState() => _RulesManagementScreenState();
}

class _RulesManagementScreenState extends ConsumerState<RulesManagementScreen> {
  final TextEditingController _searchController = TextEditingController();
  final Set<String> _selectedRuleIds = {};

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadData();
    });
  }

  Future<void> _loadData() async {
    final provider = ref.read(rulesProvider);
    await Future.wait([
      provider.loadRules(),
      provider.loadParameters(),
      provider.loadStatistics(),
    ]);
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final provider = ref.watch(rulesProvider);
    
    return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _buildHeader(context, provider),
            const SizedBox(height: 16),
            _buildStatistics(context, provider),
            const SizedBox(height: 24),
            _buildFilters(context, provider),
            const SizedBox(height: 16),
            Expanded(
              child: _buildRulesTable(context, provider),
            ),
          ],
        );
  }

  Widget _buildHeader(BuildContext context, RulesNotifier provider) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Quản lý quy tắc pháp lý',
                    style: Theme.of(context).textTheme.displaySmall,
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Cập nhật và quản lý bộ quy tắc phân tích động',
                    style: Theme.of(context).textTheme.bodyMedium,
                  ),
                ],
              ),
            ),
            const SizedBox(width: 16),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              children: [
                // Parameters button
                OutlinedButton.icon(
                  onPressed: () => _showParametersDialog(context),
                  icon: const Icon(Icons.settings, size: 18),
                  label: const Text('Tham số'),
                ),
                // Refresh button
                OutlinedButton.icon(
                  onPressed: provider.isLoading ? null : _loadData,
                  icon: const Icon(Icons.refresh, size: 18),
                  label: const Text('Làm mới'),
                ),
                // Add rule button
                ElevatedButton.icon(
                  onPressed: () => _showRuleFormDialog(context),
                  icon: const Icon(Icons.add, size: 18),
                  label: const Text('Thêm quy tắc'),
                ),
              ],
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildStatistics(BuildContext context, RulesNotifier provider) {
    final stats = provider.statistics;
    if (stats == null) return const SizedBox.shrink();

    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        children: [
          SizedBox(
            width: 200,
            child: _buildStatCard(
              context,
              'Tổng quy tắc',
              stats.totalRules.toString(),
              Icons.rule,
              Colors.blue,
            ),
          ),
          const SizedBox(width: 16),
          SizedBox(
            width: 200,
            child: _buildStatCard(
              context,
              'Đang hoạt động',
              stats.activeRules.toString(),
              Icons.check_circle,
              Colors.green,
            ),
          ),
          const SizedBox(width: 16),
          SizedBox(
            width: 200,
            child: _buildStatCard(
              context,
              'Nghiêm trọng',
              (stats.bySeverity['critical'] ?? 0).toString(),
              Icons.warning,
              AppTheme.riskHigh,
            ),
          ),
          const SizedBox(width: 16),
          SizedBox(
            width: 200,
            child: _buildStatCard(
              context,
              'Cao',
              (stats.bySeverity['high'] ?? 0).toString(),
              Icons.priority_high,
              Colors.orange,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildStatCard(
    BuildContext context,
    String label,
    String value,
    IconData icon,
    Color color,
  ) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: color.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Icon(icon, color: color, size: 24),
            ),
            const SizedBox(width: 12),
            Flexible(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    value,
                    style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                          fontWeight: FontWeight.bold,
                        ),
                    overflow: TextOverflow.ellipsis,
                  ),
                  Text(
                    label,
                    style: Theme.of(context).textTheme.bodySmall,
                    overflow: TextOverflow.ellipsis,
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFilters(BuildContext context, RulesNotifier provider) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Wrap(
              spacing: 16,
              runSpacing: 16,
              children: [
                // Search
                SizedBox(
                  width: 300,
                  child: TextField(
                    controller: _searchController,
                    decoration: const InputDecoration(
                      hintText: 'Tìm kiếm...',
                      prefixIcon: Icon(Icons.search),
                      border: OutlineInputBorder(),
                      isDense: true,
                      contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                    ),
                    onChanged: (value) {
                      provider.setSearchQuery(value);
                    },
                  ),
                ),
                // Category filter
                SizedBox(
                  width: 180,
                  child: DropdownButtonFormField<String>(
                    value: provider.categoryFilter,
                    decoration: const InputDecoration(
                      labelText: 'Danh mục',
                      border: OutlineInputBorder(),
                      isDense: true,
                      contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                    ),
                    items: const [
                      DropdownMenuItem(value: null, child: Text('Tất cả')),
                      DropdownMenuItem(value: 'working_hours', child: Text('Giờ làm việc')),
                      DropdownMenuItem(value: 'salary', child: Text('Lương')),
                      DropdownMenuItem(value: 'mandatory', child: Text('Bắt buộc')),
                      DropdownMenuItem(value: 'fairness', child: Text('Công bằng')),
                    ],
                    onChanged: (value) => provider.setCategoryFilter(value),
                  ),
                ),
                // Severity filter
                SizedBox(
                  width: 180,
                  child: DropdownButtonFormField<String>(
                    value: provider.severityFilter,
                    decoration: const InputDecoration(
                      labelText: 'Mức độ',
                      border: OutlineInputBorder(),
                      isDense: true,
                      contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                    ),
                    items: const [
                      DropdownMenuItem(value: null, child: Text('Tất cả')),
                      DropdownMenuItem(value: 'critical', child: Text('Nghiêm trọng')),
                      DropdownMenuItem(value: 'high', child: Text('Cao')),
                      DropdownMenuItem(value: 'medium', child: Text('Trung bình')),
                      DropdownMenuItem(value: 'low', child: Text('Thấp')),
                    ],
                    onChanged: (value) => provider.setSeverityFilter(value),
                  ),
                ),
                // Active only checkbox
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Checkbox(
                      value: provider.activeOnly,
                      onChanged: (value) => provider.setActiveOnly(value ?? false),
                    ),
                    const Text('Chỉ hoạt động'),
                  ],
                ),
                // Clear filters
                TextButton.icon(
                  onPressed: () {
                    _searchController.clear();
                    provider.clearFilters();
                  },
                  icon: const Icon(Icons.clear),
                  label: const Text('Xóa bộ lọc'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildRulesTable(BuildContext context, RulesNotifier provider) {
    if (provider.isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (provider.error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline, size: 48, color: Colors.red),
            const SizedBox(height: 16),
            Text('Lỗi: ${provider.error}'),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _loadData,
              child: const Text('Thử lại'),
            ),
          ],
        ),
      );
    }

    final rules = provider.rules;

    if (rules.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.rule, size: 48, color: Colors.grey),
            const SizedBox(height: 16),
            const Text('Không có quy tắc nào'),
            const SizedBox(height: 16),
            ElevatedButton.icon(
              onPressed: () => _showRuleFormDialog(context),
              icon: const Icon(Icons.add),
              label: const Text('Thêm quy tắc đầu tiên'),
            ),
          ],
        ),
      );
    }

    return Card(
      child: Column(
        children: [
          // Bulk actions
          if (_selectedRuleIds.isNotEmpty)
            Container(
              padding: const EdgeInsets.all(16),
              color: Colors.blue.withOpacity(0.1),
              child: Wrap(
                spacing: 8,
                runSpacing: 8,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  Text('${_selectedRuleIds.length} quy tắc được chọn'),
                  const SizedBox(width: 16),
                  TextButton.icon(
                    onPressed: () => _bulkActivate(context, provider, true),
                    icon: const Icon(Icons.check_circle, size: 18),
                    label: const Text('Kích hoạt'),
                  ),
                  TextButton.icon(
                    onPressed: () => _bulkActivate(context, provider, false),
                    icon: const Icon(Icons.cancel, size: 18),
                    label: const Text('Vô hiệu hóa'),
                  ),
                  TextButton.icon(
                    onPressed: () => _bulkDelete(context, provider),
                    icon: const Icon(Icons.delete, size: 18, color: Colors.red),
                    label: const Text('Xóa', style: TextStyle(color: Colors.red)),
                  ),
                  TextButton(
                    onPressed: () => setState(() => _selectedRuleIds.clear()),
                    child: const Text('Bỏ chọn'),
                  ),
                ],
              ),
            ),
          // Table
          Expanded(
            child: SingleChildScrollView(
              scrollDirection: Axis.vertical,
              child: SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: DataTable(
                  showCheckboxColumn: true,
                  columnSpacing: 16,
                  horizontalMargin: 12,
                  dataRowHeight: 60,
                  columns: const [
                    DataColumn(label: Text('ID')),
                    DataColumn(label: Text('Tên quy tắc')),
                    DataColumn(label: Text('Danh mục')),
                    DataColumn(label: Text('Mức độ')),
                    DataColumn(label: Text('Loại')),
                    DataColumn(label: Text('Trạng thái')),
                    DataColumn(label: Text('Hệ thống')),
                    DataColumn(label: Text('Thao tác')),
                  ],
                  rows: rules.map((rule) => _buildDataRow(context, provider, rule)).toList(),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  DataRow _buildDataRow(BuildContext context, RulesNotifier provider, Rule rule) {
    final isSelected = _selectedRuleIds.contains(rule.ruleId);

    return DataRow(
      selected: isSelected,
      onSelectChanged: (selected) {
        setState(() {
          if (selected == true) {
            _selectedRuleIds.add(rule.ruleId);
          } else {
            _selectedRuleIds.remove(rule.ruleId);
          }
        });
      },
      cells: [
        DataCell(
          SizedBox(
            width: 100,
            child: Text(
              rule.ruleId,
              style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
            ),
          ),
        ),
        DataCell(
          SizedBox(
            width: 250,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(
                  rule.ruleName,
                  style: const TextStyle(fontWeight: FontWeight.w600),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                if (rule.description != null)
                  Text(
                    rule.description!,
                    style: Theme.of(context).textTheme.bodySmall,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
              ],
            ),
          ),
        ),
        DataCell(
          SizedBox(
            width: 100,
            child: Text(
              rule.categoryLabel,
              overflow: TextOverflow.ellipsis,
            ),
          ),
        ),
        DataCell(
          SizedBox(
            width: 100,
            child: _buildSeverityBadge(rule.severity, rule.severityLabel),
          ),
        ),
        DataCell(
          SizedBox(
            width: 80,
            child: Text(
              rule.ruleType,
              overflow: TextOverflow.ellipsis,
            ),
          ),
        ),
        DataCell(
          Switch(
            value: rule.isActive,
            onChanged: (value) async {
              final success = await provider.toggleRuleActive(rule.ruleId, value);
              if (success && context.mounted) {
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(
                    content: Text(value ? 'Đã kích hoạt quy tắc' : 'Đã vô hiệu hóa quy tắc'),
                  ),
                );
              }
            },
          ),
        ),
        DataCell(
          rule.isSystemRule
              ? const Icon(Icons.lock, size: 16, color: Colors.grey)
              : const SizedBox.shrink(),
        ),
        DataCell(
          SizedBox(
            width: 140,
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                IconButton(
                  icon: const Icon(Icons.science, size: 18),
                  tooltip: 'Test quy tắc',
                  padding: const EdgeInsets.all(8),
                  constraints: const BoxConstraints(),
                  onPressed: () => _showTestDialog(context, rule),
                ),
                IconButton(
                  icon: const Icon(Icons.edit, size: 18),
                  tooltip: 'Sửa',
                  padding: const EdgeInsets.all(8),
                  constraints: const BoxConstraints(),
                  onPressed: () => _showRuleFormDialog(context, rule: rule),
                ),
                IconButton(
                  icon: const Icon(Icons.delete, size: 18, color: AppTheme.riskHigh),
                  tooltip: 'Xóa',
                  padding: const EdgeInsets.all(8),
                  constraints: const BoxConstraints(),
                  onPressed: rule.isSystemRule
                      ? null
                      : () => _deleteRule(context, provider, rule),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildSeverityBadge(String severity, String label) {
    Color color;
    switch (severity) {
      case 'critical':
        color = AppTheme.riskHigh;
        break;
      case 'high':
        color = Colors.orange;
        break;
      case 'medium':
        color = AppTheme.riskMedium;
        break;
      case 'low':
        color = AppTheme.riskLow;
        break;
      default:
        color = Colors.grey;
    }

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(4),
      ),
      child: Text(
        label,
        style: TextStyle(
          color: color,
          fontWeight: FontWeight.w600,
          fontSize: 12,
        ),
      ),
    );
  }

  void _showRuleFormDialog(BuildContext context, {Rule? rule}) {
    showDialog(
      context: context,
      builder: (context) => RuleFormDialog(rule: rule),
    ).then((result) {
      if (result == true) {
        _loadData();
      }
    });
  }

  void _showTestDialog(BuildContext context, Rule rule) {
    showDialog(
      context: context,
      builder: (context) => RuleTestDialog(rule: rule),
    );
  }

  void _showParametersDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => const ParametersDialog(),
    ).then((result) {
      if (result == true) {
        _loadData();
      }
    });
  }

  Future<void> _deleteRule(BuildContext context, RulesNotifier provider, Rule rule) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Xác nhận xóa'),
        content: Text('Bạn có chắc muốn xóa quy tắc "${rule.ruleName}"?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Hủy'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
            child: const Text('Xóa'),
          ),
        ],
      ),
    );

    if (confirmed == true && context.mounted) {
      final success = await provider.deleteRule(rule.ruleId);
      if (success && context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Đã xóa quy tắc')),
        );
      }
    }
  }

  Future<void> _bulkActivate(BuildContext context, RulesNotifier provider, bool isActive) async {
    final success = await provider.bulkActivateRules(_selectedRuleIds.toList(), isActive);
    if (success && context.mounted) {
      setState(() => _selectedRuleIds.clear());
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(isActive ? 'Đã kích hoạt các quy tắc' : 'Đã vô hiệu hóa các quy tắc'),
        ),
      );
    }
  }

  Future<void> _bulkDelete(BuildContext context, RulesNotifier provider) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Xác nhận xóa'),
        content: Text('Bạn có chắc muốn xóa ${_selectedRuleIds.length} quy tắc?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Hủy'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
            child: const Text('Xóa'),
          ),
        ],
      ),
    );

    if (confirmed == true && context.mounted) {
      final success = await provider.bulkDeleteRules(_selectedRuleIds.toList());
      if (success && context.mounted) {
        setState(() => _selectedRuleIds.clear());
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Đã xóa các quy tắc')),
        );
      }
    }
  }
}
