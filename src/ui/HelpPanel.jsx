import { Button, Popover } from '@mantine/core'
import { useDisclosure, useHotkeys } from '@mantine/hooks'
import { motion } from 'motion/react'
import { CircleHelp } from 'lucide-react'
import styles from './MapOverlay.module.css'

export default function HelpPanel() {
  const [opened, { close, toggle }] = useDisclosure()
  useHotkeys(opened ? [['Escape', close]] : [])

  return (
    <Popover position="bottom-end" opened={opened} onDismiss={close}>
      <Popover.Target>
        <Button component={motion.button} className={styles.help} variant="default"
          leftSection={<CircleHelp size={18} />} whileTap={{ scale: 0.94 }} onClick={toggle}>
          操作指南
        </Button>
      </Popover.Target>
      <Popover.Dropdown className={styles.guide}>
        <span>平移地图</span><span>左键拖动</span>
        <span>旋转与倾斜</span><span>右键拖动</span>
        <span>缩放地图</span><span>滚动滚轮</span>
      </Popover.Dropdown>
    </Popover>
  )
}
