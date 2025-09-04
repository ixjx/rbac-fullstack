import { dayjs } from 'element-plus'

export const timeFormatter = (row, column, time) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}
