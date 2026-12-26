import { mountBook } from '../textbook/Reader'
import { chapters } from './chapters'
const refs = <footer><strong>참고자료</strong> · 제27회(2026년) 정보시스템감리사 자격검정 A형 26~50번의 검색 가능 텍스트(가답안 포함 시험지, 정답표 전체 대조 아님). 예상문제는 자체 작성.<br/><a href="https://www.computer.org/education/bodies-of-knowledge/software-engineering/topics" target="_blank" rel="noopener">IEEE SWEBOK V4.0</a> · <a href="https://scrumguides.org/scrum-guide.html" target="_blank" rel="noopener">Scrum Guide 2020</a> · <a href="https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/" target="_blank" rel="noopener">ISTQB CTFL V4.0</a><br/>비공식 수험 학습자료 · 판본과 문제의 전제조건을 우선 적용합니다.</footer>
mountBook(chapters,'소프트웨어공학','gomsbook-exam-se-v1',refs)
