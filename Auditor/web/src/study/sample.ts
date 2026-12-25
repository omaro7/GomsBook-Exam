export const samples = [
  {
    "questionId": "AUDITOR-2026-A-019",
    "year": 2026,
    "examType": "A",
    "category": "감리 및 사업관리",
    "questionNo": 19,
    "question": "의사소통 당사자의 수가 5명에서 7명으로 2명이\n더 늘었다면 의사소통 채널 수는 현재보다 얼마나\n증가하는가?",
    "options": [
      "2개",
      "4개",
      "11개",
      "15개"
    ],
    "answer": 3,
    "answerStatus": "PROVISIONAL",
    "sourcePage": 4,
    "assets": [],
    "explanation": "의사소통 채널 수는 n(n-1)/2입니다. 5명일 때 10개, 7명일 때 21개이므로 11개 증가합니다.",
    "optionExplanations": [
      "2는 채널 수의 차이가 아닙니다.",
      "4는 채널 수의 차이가 아닙니다.",
      "21−10=11개입니다.",
      "15는 채널 수의 차이가 아닙니다."
    ],
    "terms": [
      {
        "name": "의사소통 채널",
        "definition": "n명이 서로 양방향으로 소통할 때 가능한 쌍의 수는 n(n-1)/2입니다."
      }
    ]
  },
  {
    "questionId": "AUDITOR-2026-A-037",
    "year": 2026,
    "examType": "A",
    "category": "소프트웨어 공학",
    "questionNo": 37,
    "question": "Git 버전관리 시스템에 대한 (가)~(라)에 해당하는\n명령을 순서대로 가장 적절하게 나열한 것은?\n가. 원격 저장소를 로컬 저장소로 복제\n나. 로컬 저장소 변경을 원격 저장소에 반영\n다. 원격 저장소 브랜치의 변경을 로컬 저장소로\n가져오되 merge는 안 함\n라. 원격 저장소 브랜치의 변경을 로컬 저장소로\n가져와서 merge를 실시함",
    "options": [
      "clone, push, fetch, pull",
      "clone, commit, fetch, pull",
      "fetch, push, pull, commit",
      "fetch, commit, pull, push"
    ],
    "answer": 1,
    "answerStatus": "PROVISIONAL",
    "sourcePage": 8,
    "assets": [],
    "explanation": "clone은 복제, push는 원격 반영, fetch는 병합 없는 가져오기, pull은 가져오기 후 통합입니다.",
    "optionExplanations": [
      "네 명령이 순서대로 일치합니다.",
      "commit은 로컬 기록이며 원격 반영이 아닙니다.",
      "fetch는 저장소 복제가 아닙니다.",
      "fetch는 저장소 복제가 아니며 commit은 원격 반영이 아닙니다."
    ],
    "terms": [
      {
        "name": "clone",
        "definition": "원격 저장소를 로컬에 복제하는 Git 명령입니다."
      },
      {
        "name": "push",
        "definition": "로컬 커밋을 원격 저장소로 전송합니다."
      },
      {
        "name": "fetch",
        "definition": "원격 변경을 가져오되 현재 브랜치와 자동 통합하지 않습니다."
      },
      {
        "name": "pull",
        "definition": "원격 변경을 가져온 뒤 설정에 따라 병합 또는 리베이스합니다."
      }
    ]
  },
  {
    "questionId": "AUDITOR-2026-A-051",
    "year": 2026,
    "examType": "A",
    "category": "데이터베이스",
    "questionNo": 51,
    "question": "다음은 JDBC 환경에서 자바 응용 프로그램이\n데이터베이스에 연결되어 SQL을 수행하는 과정의\n일부를 나열한 것이다. 그 처리 순서가 올바른 것은?\n가. 요청된 SQL 문을 DBMS가 실행한다. 나. 등록된 드라이버 중 적합한 드라이버를 선택하여\n연결을 위임한다. 다. 자바 응용 프로그램이 getConnection()을 호출한다. 라. 드라이버가 DBMS와 네트워크 소켓 연결을 설정\n한다. 마. Statement 또는 PreparedStatement 객체를 생성\n한다.",
    "options": [
      "나 → 다 → 라 → 마 → 가",
      "다 → 라 → 가 → 나 → 마",
      "다 → 나 → 라 → 마 → 가",
      "다 → 라 → 마 → 나 → 가"
    ],
    "answer": 3,
    "answerStatus": "PROVISIONAL",
    "sourcePage": 12,
    "assets": [],
    "explanation": "getConnection 호출 후 드라이버 선택, 연결, Statement 생성, SQL 실행 순서입니다.",
    "optionExplanations": [
      "드라이버 선택 전에 getConnection 호출이 이루어집니다.",
      "연결 위임과 Statement 생성 순서가 잘못되었습니다.",
      "다 → 나 → 라 → 마 → 가입니다.",
      "드라이버 선택은 연결 설정보다 앞섭니다."
    ],
    "terms": [
      {
        "name": "JDBC",
        "definition": "Java 응용 프로그램이 데이터베이스와 연결하고 SQL을 실행하기 위한 표준 API입니다."
      },
      {
        "name": "PreparedStatement",
        "definition": "매개변수를 바인딩할 수 있는 사전 준비 SQL 실행 객체입니다."
      }
    ]
  },
  {
    "questionId": "AUDITOR-2026-A-099",
    "year": 2026,
    "examType": "A",
    "category": "시스템 구조",
    "questionNo": 99,
    "question": "사전 학습된 대규모 모델은 이미 방대한 데이터로 학습했지만, 새로운 데이터를 처리하거나 특정 작업에 맞추려면 추가적인 파인튜팅이 필요하다. 사전 학습된 모델의 구조를 그대로 유지하면서 필요한 만큼만 파라미터를 효율적으로 수정하는 기술로 가장 적절한 것은?",
    "options": [
      "RLHF(Reinforcement Learning from Human Feedback)",
      "LoRA(Low-Rank Adaptation)",
      "RAG(Retrieval-Augmented Generation)",
      "Few-shot Prompting"
    ],
    "answer": 2,
    "answerStatus": "PROVISIONAL",
    "sourcePage": 20,
    "assets": [],
    "explanation": "LoRA는 기존 모델 가중치를 동결하고 저랭크 행렬을 학습하는 파라미터 효율적 미세조정(PEFT) 방식입니다.",
    "optionExplanations": [
      "사람의 피드백을 활용한 학습 방식입니다.",
      "저랭크 행렬을 학습하므로 파라미터 효율적입니다.",
      "외부 지식 검색으로 생성 결과를 보강합니다.",
      "프롬프트에 소수의 예시를 제공합니다."
    ],
    "terms": [
      {
        "name": "LoRA",
        "definition": "Low-Rank Adaptation. 기존 가중치를 동결하고 저랭크 행렬의 곱으로 가중치 변화를 표현하는 미세조정 기법입니다."
      },
      {
        "name": "RLHF",
        "definition": "Reinforcement Learning from Human Feedback. 사람의 선호 정보를 활용해 모델 행동을 개선하는 학습 방식입니다."
      },
      {
        "name": "RAG",
        "definition": "Retrieval-Augmented Generation. 외부 지식을 검색해 모델 입력에 제공하는 생성 방식입니다."
      },
      {
        "name": "Few-shot Prompting",
        "definition": "프롬프트에 소수의 입출력 예시를 제공하는 기법입니다."
      },
      {
        "name": "PEFT",
        "definition": "Parameter-Efficient Fine-Tuning. 모델 전체 대신 일부 파라미터 또는 추가 파라미터를 학습합니다."
      }
    ]
  },
  {
    "questionId": "AUDITOR-2026-A-100",
    "year": 2026,
    "examType": "A",
    "category": "시스템 구조",
    "questionNo": 100,
    "question": "도커 컨테이너(Container)와 가상 머신(Virtual Machine)의\n차이점에 대한 설명으로 가장 적절한 것은?",
    "options": [
      "컨테이너는 하드웨어 수준의 가상화를 제공하여\n보안성이 가상 머신보다 뛰어나다.",
      "가상 머신은 하이퍼바이저 없이 작동하며, 컨테\n이너는 반드시 하이퍼바이저가 필요하다.",
      "가상 머신은 호스트 OS의 커널을 공유하지만, 컨테이너는 독립된 커널을 포함한다.",
      "컨테이너는 가상 머신보다 오버헤드가 적고 시작\n속도가 매우 빠르다."
    ],
    "answer": 4,
    "answerStatus": "PROVISIONAL",
    "sourcePage": 20,
    "assets": [],
    "explanation": "일반적인 컨테이너는 호스트 커널을 공유해 별도 게스트 OS를 실행하는 가상 머신보다 오버헤드가 작습니다.",
    "optionExplanations": [
      "컨테이너는 일반적으로 OS 수준 격리를 사용합니다.",
      "가상 머신은 일반적으로 하이퍼바이저를 사용합니다.",
      "커널 공유 관계가 반대로 서술되었습니다.",
      "별도 게스트 OS가 필요하지 않아 일반적으로 시작이 빠릅니다."
    ],
    "terms": [
      {
        "name": "컨테이너",
        "definition": "프로세스와 자원을 격리하는 실행 환경으로 일반적으로 호스트 커널을 공유합니다."
      },
      {
        "name": "가상 머신",
        "definition": "가상 하드웨어 위에서 독립된 게스트 운영체제를 실행하는 환경입니다."
      }
    ]
  },
  {
    "questionId": "AUDITOR-2026-A-112",
    "year": 2026,
    "examType": "A",
    "category": "보안",
    "questionNo": 112,
    "question": "다음 중 클라우드 환경에서 API 키가 코드 저장소에\n노출된 사실이 확인되었을 때, 즉각적인 대응으로\n가장 적절한 것은?",
    "options": [
      "노출된 키를 폐기하고 새 키를 발급한다.",
      "코드 저장소 접근 권한을 제한한다.",
      "API 키는 일정 기간 후 자동 만료되므로 별도의\n조치는 필요치 않다.",
      "키를 암호화 시킨다."
    ],
    "answer": 1,
    "answerStatus": "PROVISIONAL",
    "sourcePage": 23,
    "assets": [],
    "explanation": "노출된 키는 이미 유출된 것으로 간주하여 폐기하고 새 키를 발급해야 합니다. 이후 사용 기록도 점검합니다.",
    "optionExplanations": [
      "노출된 자격증명을 즉시 무효화합니다.",
      "저장소 제한만으로 이미 노출된 키를 무효화할 수 없습니다.",
      "자동 만료를 기다리면 악용 위험이 남습니다.",
      "암호화만으로 이미 노출된 키를 무효화하지 못합니다."
    ],
    "terms": [
      {
        "name": "API 키",
        "definition": "API 호출 주체를 식별하거나 인증하는 자격증명입니다. 노출 시 폐기 및 교체가 필요합니다."
      },
      {
        "name": "키 로테이션",
        "definition": "기존 자격증명을 폐기하고 새 자격증명으로 교체하는 절차입니다."
      }
    ]
  }
];
