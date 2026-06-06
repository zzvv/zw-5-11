<template>
  <div>
    <h2>可选课程</h2>
    <el-form :inline="true" :model="filters" style="margin-top: 15px">
      <el-form-item label="课程名称">
        <el-input v-model="filters.keyword" placeholder="搜索课程名称/代码" clearable @clear="loadData" @keyup.enter="loadData" />
      </el-form-item>
      <el-form-item label="授课教师">
        <el-select v-model="filters.teacher_name" placeholder="选择教师" clearable @change="loadData" @clear="loadData">
          <el-option v-for="t in teachers" :key="t.id" :label="t.real_name" :value="t.real_name" />
        </el-select>
      </el-form-item>
      <el-form-item label="上课时间">
        <el-select v-model="filters.schedule_day" placeholder="选择星期" clearable @change="loadData" @clear="loadData" style="width: 110px">
          <el-option label="周一" value="周一" />
          <el-option label="周二" value="周二" />
          <el-option label="周三" value="周三" />
          <el-option label="周四" value="周四" />
          <el-option label="周五" value="周五" />
          <el-option label="周六" value="周六" />
          <el-option label="周日" value="周日" />
        </el-select>
        <el-select v-model="filters.schedule_time" placeholder="选择时间段" clearable @change="loadData" @clear="loadData" style="width: 150px; margin-left: 8px">
          <el-option v-for="t in scheduleTimes" :key="t" :label="t" :value="t" />
        </el-select>
      </el-form-item>
      <el-form-item label="课程类型">
        <el-select v-model="filters.course_type" placeholder="选择类型" clearable @change="loadData" @clear="loadData">
          <el-option v-for="t in courseTypes" :key="t" :label="t" :value="t" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="loadData">搜索</el-button>
        <el-button @click="clearFilters">清空筛选</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="courses" v-loading="loading" style="margin-top: 15px">
      <el-table-column prop="code" label="课程代码" width="100" />
      <el-table-column prop="name" label="课程名称" />
      <el-table-column prop="course_type" label="课程类型" width="110" />
      <el-table-column prop="credit" label="学分" width="80" />
      <el-table-column prop="teacher_name" label="授课教师" />
      <el-table-column prop="schedule_day" label="星期" width="70" />
      <el-table-column prop="schedule_time" label="时间" />
      <el-table-column prop="location" label="教室" />
      <el-table-column prop="enrolled" label="已选/容量">
        <template #default="scope">
          {{ scope.row.enrolled }}/{{ scope.row.capacity }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'open' ? 'success' : 'danger'">
            {{ scope.row.status === 'open' ? '可选' : scope.row.status === 'full' ? '已满' : '关闭' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="scope">
          <el-button v-if="scope.row.status === 'open'" type="primary" size="small" @click="enroll(scope.row.id)">选课</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-empty v-if="!loading && courses.length === 0" description="没有符合条件的课程，试试调整筛选条件" style="margin-top: 40px">
      <el-button type="primary" @click="clearFilters">清空筛选</el-button>
    </el-empty>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const courses = ref([])
const teachers = ref([])
const loading = ref(false)
const filters = ref({
  keyword: '',
  teacher_name: '',
  schedule_day: '',
  schedule_time: '',
  course_type: ''
})

const courseTypes = computed(() => {
  const set = new Set()
  courses.value.forEach(c => { if (c.course_type) set.add(c.course_type) })
  return Array.from(set)
})

const scheduleTimes = computed(() => {
  const set = new Set()
  courses.value.forEach(c => { if (c.schedule_time) set.add(c.schedule_time) })
  return Array.from(set)
})

const clearFilters = () => {
  filters.value = {
    keyword: '',
    teacher_name: '',
    schedule_day: '',
    schedule_time: '',
    course_type: ''
  }
  loadData()
}

const enroll = async (id) => {
  await request.post(`/enrollments/enroll/${id}`)
  ElMessage.success('选课成功')
  loadData()
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {}
    if (filters.value.keyword) params.keyword = filters.value.keyword
    if (filters.value.teacher_name) params.teacher_name = filters.value.teacher_name
    if (filters.value.schedule_day) params.schedule_day = filters.value.schedule_day
    if (filters.value.schedule_time) params.schedule_time = filters.value.schedule_time
    if (filters.value.course_type) params.course_type = filters.value.course_type
    courses.value = await request.get('/courses', { params })
  } finally {
    loading.value = false
  }
}

const loadTeachers = async () => {
  teachers.value = await request.get('/courses/teachers/list')
}

onMounted(() => {
  loadTeachers()
  loadData()
})
</script>
