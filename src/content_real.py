# -*- coding: utf-8 -*-
"""2024–2025 学年第 1 学期《程序设计基础》A 卷（24CA）真题数据。"""

REAL = [
    {
        "title": "一、程序分析题",
        "score": "每小题 5 分，共 10 分",
        "items": [
            {
                "kp": "字符输入 / ASCII",
                "stemHTML": """<p>阅读程序，回答问题：</p>
<pre><code>#include &lt;stdio.h&gt;
int main(){
    char ch1, ch2;
    int n1, n2;
    ch1 = getchar();
    ch2 = getchar();
    n1 = ch1 - '0';
    n2 = n1 * 10 + (ch2 - '0');
    printf("%d", n2);
    return 0;
}</code></pre>
<p>（1）从键盘输入 <b>14</b> 时，程序运行的结果是 ______。</p>
<p>（2）若把 ch1、ch2 的类型改为 int，程序运行的结果是 ______。</p>""",
                "answer": """（1）14
（2）仍是 14

getchar() 每次读一个字符：ch1='1'（ASCII 49），ch2='4'（ASCII 52）。
ch1-'0' = 49-48 = 1，ch2-'0' = 52-48 = 4，n2 = 1*10+4 = 14。
改成 int 后，getchar() 返回的仍是 49、52，减 '0' 的结果不变，所以输出不变。""",
            },
        ],
    },
    {
        "title": "二、编程题",
        "score": "每小题 10 分，共 50 分",
        "items": [
            {
                "kp": "选择结构 / 数学函数",
                "stemHTML": """<p><b>1. 计算三角形的面积。</b>从键盘输入 3 个整数保存到 a、b、c，判断能否构成三角形；能则计算并输出面积，不能则提示「输入错误」。</p>
<p>面积公式：area = √(l(l-a)(l-b)(l-c))，其中 l = (a+b+c)/2。</p>""",
                "answer": """#include <stdio.h>
#include <math.h>
int main()
{
    int a, b, c;
    printf("输入三个数：");
    scanf("%d %d %d", &a, &b, &c);          // 2分
    if (a+b>c && a+c>b && b+c>a) {           // 2分
        float l = (a+b+c)/2.0;               // 2分
        float S = sqrt(l*(l-a)*(l-b)*(l-c)); // 2分
        printf("组成的三角形面积为：%f\\n", S); // 1分
    }
    else
        printf("数据错误\\n");                 // 1分
    return 0;
}

踩分点：三边判断用 && 连接三个不等式；l 要用 2.0 保证浮点除法。""",
            },
            {
                "kp": "多分支 / 分段函数",
                "stemHTML": """<p><b>2. 函数求解。</b>输入 x，按下面的分段函数输出 y 的表达式与值：</p>
<pre><code>        ⎧ x - 1        (x &lt; 1)
y  =    ⎨ 2x + 3       (1 ≤ x &lt; 10)
        ⎩ x² + 6       (x ≥ 10)</code></pre>""",
                "answer": """#include <stdio.h>
int main() {
    int x, y;
    scanf("%d", &x);                 // 1分
    if (x < 1) {                     // 1分
        y = x - 1;                   // 1分
        printf("y=x-1=%d", y);       // 1分
    } else if (x < 10) {             // 1分
        y = 2*x + 3;                 // 1分
        printf("y=2*x+3=%d", y);
    } else {
        y = x*x + 6;                 // 1分
        printf("y=x*x+6=%d", y);
    }
    return 0;
}

踩分点：三个分支的边界（&lt;1、1≤x&lt;10、≥10）不要写错；输出格式按题目给的表达式写。""",
            },
            {
                "kp": "循环 / 素数",
                "stemHTML": """<p><b>3. 输出素数。</b>输入一个整数，计算并输出所有小于或等于该数的素数。（素数：除 1 和它本身外不能被任何整数整除的数。）</p>""",
                "answer": """#include <stdio.h>
#include <math.h>
int main()
{
    int a, i, k = 0;
    scanf("%d", &a);                 // 2分
    for (int j = 2; j <= a; j++) {   // 2分
        k = sqrt(j);                 // 2分
        for (i = 2; i <= k; i++) {   // 2分
            if (j % i == 0)          // 1分
                break;
        }
        if (i >= k + 1)              // 1分
            printf("%d ", j);
    }
    return 0;
}

踩分点：内层循环结束后靠 i 的值判断是否被整除；循环条件用 sqrt(j) 减少一半运算量。""",
            },
            {
                "kp": "数组 / 排序",
                "stemHTML": """<p><b>4. 排序并保留原序。</b>输入 a1…a20，从小到大排序后输出，并给出每个元素对应的原来次序。可用冒泡或选择排序。</p>
<p>样例输入：27, 3, 25, 27, 14, 39<br>样例输出：3→2、14→5、25→3、27→1、27→4、39→6</p>""",
                "answer": """#include <stdio.h>
int main() {
    int a[20], originalIndex[20];      // 2分
    int n = 20, i, j, minIndex, temp;
    printf("请输入数字: ");
    for (i = 0; i < n; i++) {
        scanf("%d", &a[i]);            // 2分
        originalIndex[i] = i + 1;      // 记录原始位置
    }
    for (i = 0; i < n - 1; i++) {      // 选择排序 2分
        minIndex = i;
        for (j = i + 1; j < n; j++)
            if (a[j] < a[minIndex]) minIndex = j;
        if (minIndex != i) {           // 2分
            temp = a[i]; a[i] = a[minIndex]; a[minIndex] = temp;
            temp = originalIndex[i];                       // 交换时下标一起换
            originalIndex[i] = originalIndex[minIndex];
            originalIndex[minIndex] = temp;
        }
    }
    for (i = 0; i < n; i++)            // 2分
        printf("%d   %d\\n", a[i], originalIndex[i]);
    return 0;
}

踩分点：必须开一个「原序号」数组，并在交换数据时同步交换序号——只排序不换序号是最常见的丢分点。""",
            },
            {
                "kp": "字符串 / 指针",
                "stemHTML": """<p><b>5. 字符串反序。</b>编写函数把字符串反序，在 main 中调用它处理输入的字符串。建议原型：<code>void stringInvert(char *str);</code></p>""",
                "answer": """#include <stdio.h>
void stringInvert(char *str) {         // 2分
    int length = 0;
    while (str[length] != '\\0') length++;
    int start = 0, end = length - 1;   // 1分
    while (start < end) {              // 4分
        char temp = str[start];
        str[start] = str[end];
        str[end] = temp;
        start++; end--;
    }
}
int main() {
    char input[1024];                  // 1分
    printf("请输入字符串: ");
    scanf("%s", input);
    stringInvert(input);               // 2分
    printf("反序后的字符串: %s\\n", input);
    return 0;
}

踩分点：函数参数用 char *str；首尾交换到 start &lt; end 为止；调用后原数组内容被改变（地址传递）。""",
            },
        ],
    },
    {
        "title": "三、综合题",
        "score": "每小题 20 分，共 40 分",
        "items": [
            {
                "kp": "读程序 / 函数与数组",
                "stemHTML": """<p><b>1. 阅读并理解程序。</b>（1）描述程序功能（5 分）；（2）在 // 后为每行代码写注释（15 分）。</p>
<pre><code>#include "stdio.h"
int main(){
    void cpy(char [], char []);
    char str[80], c[80];
    gets(str);
    cpy(str, c);
    printf("%s\\n", c);
    return 0;
}
void cpy(char s[], char c[]) {
    int i, j;
    for (i=0, j=0; s[i] != '\\0'; i++) {
        if (s[i]=='a'||s[i]=='A'||s[i]=='e'||s[i]=='E'||
            s[i]=='i'||s[i]=='I'||s[i]=='o'||s[i]=='O'||
            s[i]=='u'||s[i]=='U') {
            c[j] = s[i];
            j++;
        }
    }
    c[j] = '\\0';
}</code></pre>""",
                "answer": """功能（5分）：从输入的字符串中挑出所有元音字母（a e i o u，大小写都算），
按原顺序存到另一个数组里，再输出。

注释要点（15分，逐行）：
#include "stdio.h"          // 包含标准输入输出头文件
int main(){                 // 主函数
void cpy(char [], char []); // 函数声明
char str[80], c[80];        // 定义两个字符数组
gets(str);                  // 从键盘读入一行字符串
cpy(str, c);                // 调用函数，把 str 中的元音复制到 c
printf("%s\\n", c);          // 输出结果数组
return 0;
}
void cpy(char s[], char c[]) { ... }  // 定义函数，形参是两个字符数组
for (i=0, j=0; s[i] != '\\0'; i++)    // 遍历 s 直到字符串结束
if (s[i]=='a'||...||s[i]=='U')        // 判断当前字符是否元音
c[j] = s[i]; j++;                     // 是元音则复制，j 后移
c[j] = '\\0';                         // 给目标字符串补结束符（不写会乱码）""",
            },
            {
                "kp": "流程图 / 数组最值",
                "stemHTML": """<p><b>2. 阅读并理解流程图。</b>（1）描述流程图功能（5 分）；（2）根据流程图编写源代码（15 分）。</p>
<p>流程图实现：读入 8 个数存入数组，遍历数组，记录最小值和最大值所在的下标，最后输出最小、最大值。</p>""",
                "answer": """功能（5分）：输入 8 个整数，找出其中最小和最大的元素并输出。

代码（15分）：
#include <stdio.h>
#define N 8
int main() {
    int i = 0, j = 0, k = 0;
    int arr[N];                       // 2分
    for (i = 0; i < N; i++) {
        printf("Enter element %d: ", i);
        scanf("%d", &arr[i]);         // 3分
    }
    for (i = 1; i < N; i++) {
        if (arr[i] < arr[k]) k = i;   // 4分：记最小下标
        if (arr[i] > arr[j]) j = i;   // 4分：记最大下标
    }
    printf("Minimum element: %d\\n", arr[k]);  // 2分
    printf("Maximum element: %d\\n", arr[j]);
    return 0;
}""",
            },
        ],
    },
]
